#!/usr/bin/env python3
"""The safety steps of a build still run. A step that is gone, never runs or may fail
quietly leaves every other check green, so the ones that matter are listed here."""
import glob
import json
import os
import re
import subprocess
import sys
import tempfile

import yaml

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."))
fails = 0


def check(ok, what):
    global fails
    print(("ok   " if ok else "FAIL ") + what)
    fails += not ok


def load(path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


# Step name -> its if:, and what it has to run.
NOT_BARE = "${{ env.OP_BARE != 'true' }}"  # only the OnePlus 16 test kernels are bare
STEPS = {
    "Fix OPlus sched_ext leak": (NOT_BARE, "fix_oplus_scx_leak.py"),
    "Apply CVE backports": (NOT_BARE, "/cve"),
    "Charge at 900 mA from a USB port": (NOT_BARE, "oplus_usb900.patch"),
    "Full PPS charging power in every region": (NOT_BARE, "oplus_pps.patch"),
    "Stay awake only until the next alarm": (NOT_BARE, "alarmtimer_wakeup_time.patch"),
    "Find functions renamed by LTO on 5.15": ("${{ env.KERNEL_VER == '5.15' }}", "kallsyms_llvm_names.patch"),
    "Sleep without waking waiting apps": ("${{ env.KERNEL_VER == '6.1' || env.KERNEL_VER == '6.6' || env.KERNEL_VER == '6.12' }}", "freeze_without_wakeup.patch"),
    "Reserve memory for reading system files": ("${{ env.KERNEL_VER == '6.1' || env.KERNEL_VER == '6.6' || env.KERNEL_VER == '6.12' }}", "erofs_reserved_pages.patch"),
    "Remember recently used files": (NOT_BARE, "workingset_nokmem.patch"),
    "Repeat a TLB flush once per batch": ("${{ env.KERNEL_VER == '5.15' || env.KERNEL_VER == '6.1' || env.KERNEL_VER == '6.12' }}", "tlb_check.py"),
    "Write fewer f2fs checkpoints": ("${{ env.KERNEL_VER == '5.10' || env.KERNEL_VER == '5.15' }}", "f2fs_fewer_checkpoints.patch"),
    "Verify system files with priority on 5.10": ("${{ env.KERNEL_VER == '5.10' }}", "verity_ux_worker.patch"),
    "Shorter RCU waits on 5.10": ("${{ env.KERNEL_VER == '5.10' }}", "rcu_exp_kthread.patch"),
    "Leave idle cores alone on 6.1": ("${{ env.KERNEL_VER == '6.1' }}", "# CONFIG_KFENCE_STATIC_KEYS is not set"),
    "Keep WireGuard keys while asleep on 6.12": ("${{ env.KERNEL_VER == '6.12' }}", "CONFIG_PM_USERSPACE_AUTOSLEEP=y"),
    "Throttle no longer than needed on 6.12": ("${{ env.KERNEL_VER == '6.12' }}", "thermal_step_wise_gen5"),
    "Stock module hooks": (NOT_BARE, "hook_check.py"),
    "Verify NoMount stack": ("${{ env.OP_NMS == 'true' }}", "apply_nomount_stack.sh"),
    "Keep app seccomp filters when KSU grants root": (NOT_BARE, ""),
    "Park dmabuf_info in KABI slot 5": ("${{ env.KERNEL_VER == '6.1' }}", ""),
    "Apply CVE-2026-43499 rtmutex fix": ("${{ env.KERNEL_VER == '6.12' }}", ""),
    "Repair SUSFS (no NoMount)": ("${{ env.SUSFS_ON == 'true' && env.OP_NMS != 'true' }}", "fix_susfs_runtime.py"),
    "Turn off what has never booted on 6.18": ("${{ env.OP_BARE == 'true' }}", "ksu_preinit_enabled = false"),
    "Turn on game controller options": ("${{ env.OP_CONTROLLERS == 'true' && env.OP_BARE != 'true' }}", "JOYSTICK_XPAD_FF"),
    "Build Kernel": (None, "required_options.py"),
    "KMI check": ("${{ always() && steps.build_kernel_step.outcome == 'success' }}", "kmi_step.sh"),
    "Boot test": (None, "boot_test.sh"),
    "Add Nintendo Switch 2 controllers": ("${{ env.OP_CONTROLLERS == 'true' && env.OP_BARE != 'true' }}", "nintendo_switch2_android"),
    "Show big ISO images as a DVD": ("${{ env.OP_BIG_ISO == 'true' && env.OP_BARE != 'true' }}", "usb_big_iso.patch"),
    "Turn on NTFS": ("${{ env.OP_NTFS == 'true' && env.OP_BARE != 'true' }}", "buffer_read_end.patch"),
    "Add KPM": ("${{ env.OP_KPM == 'true' && env.OP_BARE != 'true' }}", "kpm_patch.sh"),
    "Create Kernel ZIP": (None, "grep -aq KP2026 Image || "),
    "Collect Build Stats / Validate Image": (None, "for f in switch2_probe switch2_usb_probe; do"),
    "Keep the lock debug switch off on MediaTek": ("${{ env.OP_MODEL == 'OPlus-6.1-MTK' }}", "mtk_lock_debug_off.patch"),
    "Add the workqueue hook of newer MediaTek firmware": ("${{ env.OP_MODEL == 'OPlus-6.1-MTK' }}", "mtk_workqueue_hook.patch"),
    "Mark the end of the symbol markers on 6.1": ("${{ env.KERNEL_VER == '6.1' }}", "kallsyms_markers_end.patch"),
    "Keep files from older builds reachable": (NOT_BARE, "f2fs_old_build_names.patch"),
    "Apply Unicode Fix Patch": ("${{ env.OP_UNICODE == 'true' && env.OP_BARE != 'true' }}", "unicode_names_$p.patch"),
    "Pin KABI type strings": ("${{ env.OP_KABI_PIN != '' }}", ""),
    "Fix OPlus task_struct KABI slots": (NOT_BARE, "fix_oplus_task_struct_kabi.py"),
}
action = load(".github/actions/build-kernel/action.yml")
steps = {s.get("name"): s for s in action["runs"]["steps"]}
for name, (cond, runs) in STEPS.items():
    s = steps.get(name, {})
    check(bool(s.get("run")) and runs in s["run"], f"{name}: runs {runs or 'its script'}")
    check(s.get("if") == cond and not s.get("continue-on-error"), f"{name}: runs when it should and can fail the build")

check(re.search(r"does not apply to this tree\"; exit 1;", steps.get("Apply CVE backports", {}).get("run", "")), "a CVE patch that does not apply stops the build")
check(steps.get("Upload Artifacts", {}).get("if") == "success() && steps.create_zip.conclusion == 'success'", "only a build that passed uploads its ZIP")

# An input that is not passed falls back to a moving ref.
moving = {k for k, v in action["inputs"].items() if v.get("default") in ("main", "auto")}
one = load(".github/workflows/build-one-kernel.yml")
takes = one[True]["workflow_call"]["inputs"]
use = [s for s in one["jobs"]["build"]["steps"] if s.get("uses", "").endswith("actions/build-kernel")]
passed = use[0]["with"] if use else {}
missing = moving - set(passed)
check(not missing, "one kernel: passes every ref" + (f", not {sorted(missing)}" if missing else ""))
stock = [k for k in ("enable_mlgo", "enable_adios", "enable_bore") if passed.get(k) != "${{ inputs.%s && !fromJSON(inputs.kernel).bare }}" % k]
if passed.get("optimize_level") != "${{ fromJSON(inputs.kernel).bare && 'O2' || inputs.optimize_level }}":
    stock.append("optimize_level")
check(not stock, "one kernel: a bare kernel stays the stock one" + (f", not with {stock}" if stock else ""))
check(passed.get("ksu_branch_or_hash") == "${{ inputs.ksu_branch_or_hash }}", "one kernel: builds the commit it is given")
check(not one["jobs"]["build"].get("continue-on-error"), "one kernel: a failed kernel fails the run")
soft = sorted(k for k, v in takes.items() if v.get("required") is not True or "default" in v)
check(not soft, "one kernel: every input is required" + (f", not {soft}" if soft else ""))
keys = {k for p in glob.glob("configs/*.json") for k in load(p)}
with open(".github/workflows/build-one-kernel.yml", encoding="utf-8") as f:
    text = f.read()
unknown = set(re.findall(r"fromJSON\(inputs\.kernel\)\.(\w+)", text)) - keys
check(not unknown, "one kernel: reads only keys the configs have" + (f", not {sorted(unknown)}" if unknown else ""))

# The save job finds the caches by this key. "-end" keeps 6.1 from matching 6.1-MTK.
sent = next((s["with"]["key"] for s in action["runs"]["steps"] if s.get("name") == "Hand the caches to the save job"), "")
check(sent.endswith("-end") and sent.replace("env.OP_MODEL", "fromJSON(inputs.kernel).model") == one["jobs"]["save"]["env"]["HANDOVER"],
      "the save job looks for the caches where the build leaves them")
for wf in ("release", "ksu", "sukisu", "bakasu", "finasu"):
    jobs = load(f".github/workflows/build-kernel-{wf}.yml")["jobs"]
    own = load(f".github/workflows/build-kernel-{wf}.yml")[True]["workflow_call"]["inputs"]
    given = jobs["build"].get("with", {})
    check(jobs["build"].get("uses") == "./.github/workflows/build-one-kernel.yml", f"build-kernel-{wf}: builds through build-one-kernel")
    # The refs are resolved to a commit first.
    lost = {i for i in takes if i not in given} | {i for i in takes.keys() & own.keys() - {"susfs_ref", "nomount_ref", "patches_ref", "vpnhide_ref"}
                                                    if given.get(i) != "${{ inputs.%s }}" % i}
    check(not lost, f"build-kernel-{wf}: passes every input" + (f", not {sorted(lost)}" if lost else ""))
    check(given.get("ksu_branch_or_hash") == "${{ matrix.ksu_resolved_hash }}", f"build-kernel-{wf}: builds the resolved manager commit")
    check("needs.build.result == 'success'" in str(jobs["release"].get("if")), f"build-kernel-{wf}: a release needs green builds")

# Upstream code runs in the build job, so only these jobs may change the repo.
# "build" only passes the right on: in build-one-kernel its save job has it.
WRITERS = {"mirror_toolchain", "build", "release"}
for wf, writers in [("kernel-" + w, WRITERS) for w in ("release", "ksu", "sukisu", "bakasu", "finasu")] + [
        ("kernel-all", {"mirror_toolchain", "ksun", "ksu", "sukisu", "bakasu", "finasu", "release"}), ("one-kernel", {"save"})]:
    d = load(f".github/workflows/build-{wf}.yml")
    can = {n for n, j in d["jobs"].items() if "write" in str(j.get("permissions", d.get("permissions", "write")))}
    check(d.get("permissions", {}).get("contents") == "read", f"build-{wf}: a new job starts read-only")
    check(can == writers, f"build-{wf}: only {', '.join(sorted(writers))} may write" + (f", not {sorted(can ^ writers)}" if can != writers else ""))
with open(".github/actions/kernel-source-sync/sync.py", encoding="utf-8") as f:
    sync = f.read()
check(len(re.findall(r"^ +unpack\(key, strip, ", sync, re.M)) == 3 and sync.count("| tar ") == 1 and "raise WrongSource" in sync, "every source is compared with git while it unpacks")
r = subprocess.run([sys.executable, ".github/scripts/source_trees.py", "--check"], capture_output=True, text=True)
check(r.returncode == 0, "every pinned source has its git tree on record" + ("" if r.returncode == 0 else ": " + r.stdout))

# Every manager gets every input of the all-managers run that it knows.
everything = load(".github/workflows/build-kernel-all.yml")
offered = set(everything[True]["workflow_dispatch"]["inputs"])
for m, wf in (("ksun", "release"), ("ksu", "ksu"), ("sukisu", "sukisu"), ("bakasu", "bakasu"), ("finasu", "finasu")):
    known = set(load(f".github/workflows/build-kernel-{wf}.yml")[True]["workflow_call"]["inputs"])
    given = everything["jobs"][m]["with"]
    lost = {i for i in offered & known - {"mirror_toolchains"} if given.get(i) != "${{ inputs.%s }}" % i}
    check(not lost, f"all managers: {m} gets every input" + (f", not {sorted(lost)}" if lost else ""))
check(set(everything[True]["workflow_dispatch"]["inputs"]["op_model"]["options"]) == {"All"} | {"-".join((c["android_version"], c["kernel_version"])) for c in map(load, glob.glob("configs/OPlus-*.json"))},
      "all managers: every kernel version can be picked")
check("contains(needs.*.result, 'success')" in everything["jobs"]["release"]["if"].replace("!contains", ""), "all managers: one failed manager does not stop the others")

# FinaSU: only its own app gets root, and its app cannot load another NoMount next to the built-in one.
fina = next(s["run"] for s in action["runs"]["steps"] if s.get("name") == "Add FinaSU")
cert = load(".github/pins-finasu.json")["certificate"]
check(cert == {"size": "0x02cc", "sha256": "2d89b50aaf1db013c2b6738f973f48b62ea21a3a8d7216bfec3521065d448458"}
      and all(f'echo "KSU_EXPECTED_{k}=$KSU_EXPECTED_{k}"' in fina for k in ("SIZE", "HASH")), "FinaSU: the kernel trusts FinaSU's own app")
with open("patches/managers/finasu_block_nomount.patch", encoding="utf-8") as f:
    check('+static char block_modules[256] = "nomount";' in f.read()
          and 'if [ "${OP_NMS:-}" = true ]; then patches+=(finasu_block_nomount); fi' in fina, "FinaSU: a second NoMount cannot be loaded")

with open(".github/workflows/release.yml", encoding="utf-8") as f:
    release = f.read()
check('select($n[.job].result == "success")' in release, "a failed manager does not count as released")
check('[[ " $MGR_TAGS " == *" $tag "* ]] || { echo "dropping $(basename "$z")"; rm -f "$z"; }' in release, "ZIPs of a failed manager are left out")

# What each kernel must keep, written down a second time so that losing it in a config shows.
KABI_PIN = {"5.10": "oplus_binder_desc_hooks", "6.1-MTK": "oplus_lock_hooks_a17,oplus_mtk_172_compat"}
BLACKLIST = {"6.1": "oplus_bsp_sched_ext", "6.12-GEN5": "oplus_secure_guard_new,oplus_bsp_file_read_record",
             "6.12-GEN6": "oplus_secure_guard_new,oplus_bsp_file_read_record"}
every = [load(p) for p in sorted(glob.glob("configs/OPlus-*.json"))]
kernels = [c for c in every if not c["model"].startswith("OPlus-6.18")]
check(len(kernels) == 7, f"{len(kernels)} kernels, 7 expected")
for key in ("controllers", "big_iso", "ntfs"):
    unset = [c["model"] for c in every if not isinstance(c.get(key), bool)]
    check(not unset, f"every config says if {key} is on" + (f", not {unset}" if unset else ""))
unset = [c["model"] for c in kernels if not isinstance(c.get("kpm"), bool)]
check(not unset, "every config says if kpm is on" + (f", not {unset}" if unset else ""))
order = [s.get("name") for s in action["runs"]["steps"]]
check("Add KPM" in order and order.index("Add KPM") + 1 == order.index("Collect Build Stats / Validate Image") < order.index("Boot test"),
      "a kernel gets KPM before its SHA256 and the boot test")
check("kpm_installer.sh\" anykernel.sh" in steps.get("Create Kernel ZIP", {}).get("run", ""), "a KPM kernel gets the installer check")
for what, image, goes_on in (("without KPM", b"MZ\0\0", True), ("with our KPM", b"MZ\0\0KP2026\0\0", True),
                             ("patched a second time by SukiSU", b"MZ\0\0KP2026\0\0\0KP1158\0\0", False)):
    with tempfile.TemporaryDirectory() as d:
        os.mkdir(d + "/tools")
        with open(d + "/tools/ak3-core.sh", "w") as f:
            f.write('ui_print() { echo "$1"; }\nabort() { ui_print "$1"; exit 1; }\n')
        with open(d + "/anykernel.sh", "w") as f:
            f.write("block=boot\n\n. tools/ak3-core.sh\n\necho WRITTEN\n")
        with open(d + "/Image", "wb") as f:
            f.write(image)
        made = subprocess.run(["bash", ".github/scripts/kpm_installer.sh", d + "/anykernel.sh"], capture_output=True, text=True)
        r = subprocess.run(["sh", "anykernel.sh"], cwd=d, env={**os.environ, "AKHOME": d}, capture_output=True, text=True)
    right = "WRITTEN" in r.stdout and r.returncode == 0 if goes_on else "WRITTEN" not in r.stdout and r.returncode == 1 and '"Follow Kernel"' in r.stdout
    check(made.returncode == 0 and right, f"the installer {'goes on with' if goes_on else 'stops at'} a kernel {what}")
check(".stock_release, .kpm)" in steps.get("Fingerprint cache-invalidating build flags", {}).get("run", ""), "kpm keeps the build cache")
kpm = json.load(open(".github/pins-kpm.json", encoding="utf-8"))
check(re.fullmatch(r"[0-9a-f]{40}", kpm["core"]["sha"]) and re.fullmatch(r"[0-9a-f]{64}", kpm["module"]["sha256"]) and re.fullmatch(r"[0-9a-f]{40}", kpm["module"]["sha"]), "KPM is pinned")
check('Image" "$BOUTEILLE_KERNEL_PATCHES_FOLDER"' in steps.get("Add KPM", {}).get("run", ""), "KPM gets our fixes")
with open(".github/workflows/kpm-module.yml", encoding="utf-8") as f:
    module = yaml.safe_load(f)
with open(".github/workflows/release.yml", encoding="utf-8") as f:
    caller = yaml.safe_load(f)["jobs"]["kpm_module"]
check(all(p == {"contents": "read", "actions": "read"} for p in (module["permissions"], module["jobs"]["build"]["permissions"], caller["permissions"]))
      and "secrets" not in caller, "the job that runs npm packages can only read")
check("using only first %d blocks" in steps.get("Collect Build Stats / Validate Image", {}).get("run", ""), "a kernel that still cuts off big ISO images fails")
for c in kernels:
    k = c["model"].removeprefix("OPlus-")
    check(c.get("NMS") is True, f"{k}: NoMount is on")
    check((c.get("kabi_pin") or "") == KABI_PIN.get(k, ""), f"{k}: KABI pins")
    check((c.get("blacklist_modules") or "") == BLACKLIST.get(k, ""), f"{k}: module blacklist")
    check(re.fullmatch(r"op_kmi_%s(_gki)?_w\.xml" % re.escape(k.lower().replace("-", "_")), c["manifest"]), f"{k}: builds its own sources")

# The OnePlus 16 test kernels are the stock kernel plus a root manager, and one of them has SUSFS.
op16 = {c["model"]: c for c in every if c not in kernels}
check(set(op16) == {"OPlus-6.18", "OPlus-6.18-SUSFS"}, f"test kernels: {sorted(op16)}")
for k, c in op16.items():
    on = [f for f in ("NMS", "ds", "bbg", "bbr", "bbr3", "ttl", "ip_set", "unicode", "ntsync", "controllers", "big_iso", "ntfs", "hmbird") if c.get(f) is not False] + (["kpm"] if c.get("kpm") else [])
    check(c.get("bare") is True and not on, f"{k}: stock kernel plus root only" + (f", not {on}" if on else ""))
    check(c.get("susfs", "on") == ("on" if k.endswith("-SUSFS") else "off"), f"{k}: SUSFS")
    check(os.path.isfile(".github/certs/" + c.get("module_certs", "")), f"{k}: stock module certs")
check(not [c["model"] for c in kernels if c.get("bare") or c.get("susfs")], "no released kernel is bare or loses SUSFS")

# "All" builds every config, and a matrix key that does not exist is empty without a word.
VERSIONS = {f"{c['android_version']}-{c['kernel_version']}" for c in every}
KEYS = {k for c in every for k in c} | {"ksu_type", "ksu_hash", "ksu_resolved_hash", "susfs_sha"}
for wf in ("release", "ksu", "sukisu", "bakasu", "finasu"):
    with open(f".github/workflows/build-kernel-{wf}.yml", encoding="utf-8") as f:
        text = f.read()
    check(re.search(r"^ +All\) ;;$", text, re.M) and 'jq_filter="."' in text, f"build-kernel-{wf}: All picks every kernel")
    listed = yaml.safe_load(text)[True]["workflow_dispatch"]["inputs"]["op_model"]["options"]
    check(set(listed) == VERSIONS | {"All"}, f"build-kernel-{wf}: every kernel version can be picked")
    odd = set(re.findall(r"\bmatrix\.(\w+)", str(yaml.safe_load(text)["jobs"]["build"]))) - KEYS
    check(not odd, f"build-kernel-{wf}: every matrix key exists" + (f", not {sorted(odd)}" if odd else ""))

for path in sorted(glob.glob("configs/*.sh") + glob.glob(".github/scripts/*.sh")):
    r = subprocess.run(["bash", "-n", path], capture_output=True, text=True)
    check(r.returncode == 0, f"{path}: shell syntax")

# A symbol listed here may change without failing the KMI check, so nobody adds one in passing.
with open(".github/scripts/kmi_benign.tsv", encoding="utf-8") as f:
    benign = {line.split("\t")[0] for line in f if line.strip() and not line.startswith("#")}
check(benign == {"lru_gen_caps"}, f"kmi_benign.tsv allows {sorted(benign)}")

for path in sorted(glob.glob("manifests/*.xml")):
    with open(path, encoding="utf-8") as f:
        loose = [p for p in re.findall(r"<project\b[^>]*>", f.read()) if not re.search(r'revision="[0-9a-f]{40}"', p)]
    check(not loose, f"{path}: every source is a commit")

for path in sorted(glob.glob(".github/kmi/*.tsv")):
    with open(path, encoding="utf-8") as f:
        n = sum(1 for _ in f)
    check(n > 3000, f"{path}: {n} stock imports")

with open(".github/scripts/publish_release.sh", encoding="utf-8") as f:
    check("--draft" in f.read(), "a release starts as a draft")

print(f"{fails} failed")
sys.exit(1 if fails else 0)
