#!/usr/bin/env bash
# Boots a built Image in QEMU and asks the root driver for root from app processes, as a
# root app does. Fails on a panic, a hang or a refused request. A kernel with KPM also has to
# answer root with all its rights, and nobody else, and must leave file shortening alone.
# usage: boot_test.sh IMAGE
set -euo pipefail
img=$(realpath "$1")
w=$(mktemp -d)
trap 'rm -rf "$w"' EXIT

if ! command -v qemu-system-aarch64 > /dev/null || ! command -v cpio > /dev/null; then
  for try in 1 2 3; do
    if sudo DEBIAN_FRONTEND=noninteractive timeout 300 apt-get install -y -qq --no-install-recommends qemu-system-arm cpio; then break; fi
    if [ "$try" = 3 ]; then echo "::error::boot test: QEMU could not be installed"; exit 1; fi
    sleep 10
    sudo timeout 300 apt-get update -qq || true
  done
fi

# PID 1 of the test. No libc and no headers: it needs only the clang that built the kernel.
cat > "$w/init.c" <<'C'
#define APP 10123
enum { ioctl = 29, mkdirat = 34, mount = 40, truncate = 45, openat = 56, close, read = 63, write, newfstatat = 79, exit_group = 94, nanosleep = 101, capset = 91,
	sched_yield = 124, reboot = 142, setresuid = 147, setresgid = 149, setgroups = 159, prctl = 167, getuid = 174, clone = 220, wait4 = 260 };
static long sc(long nr, long a, long b, long c, long d, long e)
{
	register long x8 __asm__("x8") = nr, x0 __asm__("x0") = a, x1 __asm__("x1") = b, x2 __asm__("x2") = c, x3 __asm__("x3") = d, x4 __asm__("x4") = e;
	__asm__ volatile("svc 0" : "+r"(x0) : "r"(x8), "r"(x1), "r"(x2), "r"(x3), "r"(x4) : "memory", "cc");
	return x0;
}
#define S(nr, a, b, c, d) sc(nr, (long)(a), (long)(b), (long)(c), (long)(d), 0)
void *memset(void *p, int c, unsigned long n) { for (volatile char *q = p; n--;) *q++ = c; return p; }
void *memcpy(void *p, const void *s, unsigned long n) { volatile char *q = p; for (const char *r = s; n--;) *q++ = *r++; return p; }

static void say(const char *s) { long n = 0; while (s[n]) n++; S(write, 1, "\nBOOTTEST ", 10, 0); S(write, 1, s, n, 0); S(write, 1, "\n", 1, 0); }
static void end(const char *s) { say(s); S(reboot, 0xfee1dead, 672274793, 0x4321fedc, 0); for (;;) S(sched_yield, 0, 0, 0, 0); }
static void nap(void) { long t[2] = {0, 500000000}; S(nanosleep, t, 0, 0, 0); }

/* One entry of the driver's allow list, version 4: APP gets root with the default profile. */
struct entry {
	unsigned version; char key[256]; int uid; _Bool su;
	struct { _Bool dflt; char tmpl[256]; struct { int uid, gid; unsigned ngroups; int groups[32]; long caps[3]; char domain[64]; int ns; long flags; } p; } r;
};

static int kpm(void) { return S(truncate, 0, 0x20261000, 0, 0) == 0x20262026; }

/* KPM listens on truncate(). Every length it knows as a command has to work on a real file. */
static int truncate_works(void)
{
	static struct { char a[48]; long size, rest[9]; } st;
	S(close, S(openat, -100, "/data/file", 0101, 0600), 0, 0, 0);
	if (S(truncate, "/data/file", 0x2000, 0, 0)) return 0;
	for (long n = 0x1200; n >= 0x1000; n--)
		if (S(truncate, "/data/file", n, 0, 0) || S(newfstatat, -100, "/data/file", &st, 0) || st.size != n) return 0;
	return 1;
}

/* Root that may not load kernel modules, like the root inside a container. */
static int weak_root(void)
{
	unsigned h[2] = {0x20080522, 0}, c[6] = {~(1u << 16), ~(1u << 16), 0, ~0u, ~0u, 0};
	if (S(capset, h, c, 0, 0)) return 1;
	return S(getuid, 0, 0, 0, 0) || kpm() ? 2 : 0;
}

static int seccomp_mode(void)
{
	static char b[8192];
	long f = S(openat, -100, "/proc/self/status", 0, 0), n = S(read, f, b, sizeof b, 0);
	S(close, f, 0, 0, 0);
	for (long i = 0; i + 10 < n; i++) {
		const char *k = "\nSeccomp:\t"; long j = 0;
		while (j < 10 && b[i + j] == k[j]) j++;
		if (j == 10) return b[i + 10] - '0';
	}
	return -1;
}

static int app(int fd)
{
	/* Like zygote: a seccomp filter (mount is trapped), then the app's uid. */
	struct { unsigned short code; unsigned char jt, jf; unsigned k; } f[] = {
		{0x20, 0, 0, 0}, {0x15, 0, 1, mount}, {0x06, 0, 0, 0x00030000}, {0x06, 0, 0, 0x7fff0000} };
	struct { unsigned short len; void *f; } prog = {4, f};
	if (S(setgroups, 0, 0, 0, 0) || S(setresgid, APP, APP, APP, 0) || S(prctl, 22, 2, &prog, 0) || S(setresuid, APP, APP, APP, 0)) return 1;
	if (S(getuid, 0, 0, 0, 0) != APP || seccomp_mode() != 2) return 1;
	if (kpm()) end("FAIL an app can see KPM");
	if (S(ioctl, fd, 'K' << 8 | 1, 0, 0)) return 2;		/* GRANT_ROOT */
	return S(getuid, 0, 0, 0, 0) ? 3 : 0;
}

void _start(void)
{
	static struct entry e = {4, "com.test.app", APP, 1, {1, "", {.domain = "u:r:ksu:s0"}}};
	static const char *const why[] = {0, "FAIL the app process could not be set up", "FAIL root request refused", "FAIL root request gave no root"};
	unsigned head[2] = {0x7f4b5355, 4}, event = 1;
	int fd = -1, status = 0;

	S(mkdirat, -100, "/proc", 0755, 0); S(mount, "proc", "/proc", "proc", 0);
	S(mkdirat, -100, "/data", 0755, 0); S(mkdirat, -100, "/data/adb", 0700, 0); S(mkdirat, -100, "/data/adb/ksu", 0700, 0);
	long f = S(openat, -100, "/data/adb/ksu/.allowlist", 0101, 0644);
	S(write, f, head, sizeof head, 0); S(write, f, &e, sizeof e, 0); S(close, f, 0, 0, 0);
	say("started");
	if (kpm() != KPM) end("FAIL KPM does not answer root");
	if (!truncate_works()) end("FAIL shortening a file to 4096 to 4608 bytes does not work");
	long weak = S(clone, 17, 0, 0, 0);
	if (!weak) S(exit_group, weak_root(), 0, 0, 0);
	if (weak < 0 || S(wait4, weak, &status, 0, 0) != weak) status = 1 << 8;
	if (status) end(status == 2 << 8 ? "FAIL KPM answers root that may not load kernel modules" : "FAIL the weak root process could not be set up");
	S(reboot, 0xDEADBEEF, 0xCAFEBABE, 0, &fd);
	if (fd < 0) end("FAIL no root driver");
	S(ioctl, fd, 1L << 30 | 'K' << 8 | 3, &event, 0);	/* REPORT_EVENT post-fs-data: the driver reads its allow list */
	nap();
	for (int i = 0; i < 5; i++) {
		long pid = S(clone, 17, 0, 0, 0);
		if (!pid) S(exit_group, app(fd), 0, 0, 0);
		S(wait4, pid, &status, 0, 0);
		if (status & 0x7f) end("FAIL the app process was killed");
		if (status) end(why[status >> 8 & 3]);
	}
	nap();
	end("PASS");
}
C
grep -aq KP2026 "$img" && kpm=1 || kpm=0
clang -DKPM=$kpm --target=aarch64-linux-gnu -march=armv8-a -O1 -ffreestanding -fno-stack-protector -fno-pie -static -nostdlib -fuse-ld=lld -o "$w/init" "$w/init.c"
(cd "$w" && echo init | cpio -o -H newc --quiet > initrd)

# Prints the console. "max" has what the kernels tuned for newer cores need.
boot() {
  timeout -k 5 "${BOOT_TEST_LIMIT:-240}" qemu-system-aarch64 -M virt,gic-version=3 -cpu max,pauth-impdef=on -smp 2 -m 1024 \
    -nographic -no-reboot -nic none -kernel "$img" -initrd "$w/initrd" \
    -append "console=ttyAMA0 panic=-1 loglevel=5 rdinit=/init" < /dev/null 2>&1 | tr -d '\r' > "$w/log" || true
}

start=$SECONDS
boot
# A slow runner looks like a hang, so a boot without a verdict gets a second try.
if ! grep -aqE '^BOOTTEST (PASS|FAIL)|Kernel panic' "$w/log"; then echo "No verdict after $((SECONDS - start)) s, trying again"; boot; fi
took=$((SECONDS - start))

if grep -aq 'Kernel panic' "$w/log"; then why="the kernel panicked"
elif grep -aq '^BOOTTEST PASS' "$w/log"; then
  echo "Boot test: root request from an app works$([ "$kpm" = 0 ] || echo ", KPM answers full root only") ($took s)"
  exit 0
elif grep -aq '^BOOTTEST FAIL' "$w/log"; then why=$(sed -n 's/^BOOTTEST FAIL //p' "$w/log")
elif grep -aq '^BOOTTEST started' "$w/log"; then why="the kernel hung on the root request"
else why="the kernel did not reach user space"; fi
tail -n 80 "$w/log"
echo "::error::Boot test ($took s): $why"
exit 1
