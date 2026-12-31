import glob, json, os, re, subprocess, sys, zipfile

E = lambda k, d="": os.environ.get(k) or d
ART = "downloaded-artifacts"
ORYON_BRANCHES = {"nms/sm8750", "nms/sm8850", "nms/sm8845"}
AFDO_BRANCHES = ORYON_BRANCHES | {"nms/mt6991", "nms/sm8735", "nms/mt6789", "nms/mt6993", "nms/art"}
ROOT = E("RN_ROOT_NAME", "KernelSU")
BASE = "%s/%s" % (E("GITHUB_SERVER_URL", "https://github.com"), E("GITHUB_REPOSITORY"))
DL = "%s/releases/download/%s" % (BASE, E("NEW_TAG"))
DOC_REF = E("NEW_TAG") or E("GITHUB_REF_NAME", "master")
KF = "https://github.com/fatalcoder524/KernelFlasher/releases"
KMI = (os.environ.get("RN_KMI") or "").lower() == "true"

ICONS = [("susfs", "🧷 SUSFS"), ("nms", "🫥 NoMount"), ("vpnhide", "🕵️ VPNHide"), ("hmbird", "🐦 HMBIRD"),
         ("bbr", "🚀 BBR"), ("bbg", "🛡️ BBG"), ("ttl", "🌐 TTL"), ("ip_set", "🧱 IP_SET & IPv6 NAT"),
         ("ds", "💻 Droidspaces"), ("ntsync", "🔃 NTSync"), ("controllers", "🎮 Controllers"), ("big_iso", "💿 Big ISO boot"), ("bore", "🧠 BORE"),
         ("adios", "💾 ADIOS"), ("afdo", "📈 AutoFDO"), ("mlgo", "🤖 MLGO"), ("oryon", "🐉 Oryon")]

T = {
    "en": {"susfs_off": "off", "cve": "CVE fixes", "list": "list", "sched": "Schedulers",
           "cves": "%s critical CVE fixes", "cves_per": "%d to %d critical CVE fixes per kernel", "sep": ", ", "and": " and ",
           "bore_off": "BORE (off until `sched_bore` = 1)", "adios": ", default I/O scheduler", "bfq": " (5.10, 5.15: built in; Snapdragon firmware selects BFQ at boot)",
           "every": "On every kernel", "every_v": "WireGuard · KMI check",
           "opt": "Optimisation", "opt_v": "%s", "notes": "feature notes",
           "older": "build %s, older than the kernel's %s: upstream has no exact match",
           "debug": "Debug", "debug_v": "`debug_<device>.zip` per device in the Assets (vmlinux, System.map, Module.symvers)",
           "commit": "Commit",
           "mgr": "Manager. Install this one, and don't let it update itself past this kernel",
           "spoof": "Same manager under a random package name", "one": ". Install one of the two",
           "nomgr": "Manager | Not attached to this release. Take one built for driver %s from [%s releases](%s)",
           "nms": "NoMount Suite, optional. One metamodule at a time",
           "susfs_mod": "SUSFS module (sidex15), optional: ksu_susfs, uname spoof at boot, settings. Install it online",
           "susfs_baka": ". On BakaSU turn off SUSFS manager in the app first, or `su` breaks",
           "rk": "Re-Kernel module for app freezers, one per device: pick the one named like your kernel ZIP",
           "awg": "Kernel mode for the AmneziaWG VPN app (3.1 or newer), one per device: pick the one named like your kernel ZIP",
           "ut": "Internet from another Android phone or 4G stick over USB (RNDIS), optional module, one per device. Not needed to share this phone's own internet. This phone normally needs Android 15 or newer",
           "ug": "USB debugging only while on a PC: off when unplugged or on a charger, back on a PC if you had it on. Optional module, one for all devices",
           "rec": "Config, symbols and KMI report of each kernel", "sum": "SHA256 of every file", "file": "| File | What it is |"},
    "zh": {"susfs_off": "关闭", "cve": "CVE 修复", "list": "列表", "sched": "调度器",
           "cves": "%s 个高危 CVE 修复", "cves_per": "各内核 %d 至 %d 个高危 CVE 修复", "sep": "、", "and": " 与 ",
           "bore_off": "BORE（`sched_bore` = 1 前关闭）", "adios": "，默认 I/O 调度器", "bfq": "（5.10、5.15：已内置，高通固件开机时会选用 BFQ）",
           "every": "所有内核", "every_v": "WireGuard · KMI 检查",
           "opt": "优化", "opt_v": "%s", "notes": "功能说明",
           "older": "构建 %s，内核为 %s：上游没有该构建对应的应用",
           "debug": "调试", "debug_v": "每个机型一个 `debug_<device>.zip`（vmlinux、System.map、Module.symvers）",
           "commit": "提交",
           "mgr": "管理器。请安装此版本，并且不要让它自动更新到超出本内核的版本",
           "spoof": "同一管理器，使用随机包名", "one": "。二选一安装",
           "nomgr": "管理器 | 本次发布未附带。请从 [%s Releases](%s) 获取为驱动 %s 构建的版本",
           "nms": "NoMount Suite，可选。同一时间只能启用一个元模块",
           "susfs_mod": "SUSFS 模块（sidex15），可选：ksu_susfs、开机时伪装内核版本、SUSFS 设置。安装时请保持联网",
           "susfs_baka": "。在 BakaSU 上请先在应用中关闭 SUSFS 管理，否则 `su` 会失效",
           "rk": "Re-Kernel 模块（用于应用冻结工具），每个机型一个：选择与内核 ZIP 机型同名的那个",
           "awg": "AmneziaWG VPN 应用（3.1 或更新版本）的内核模式，每个机型一个：选择与内核 ZIP 机型同名的那个",
           "ut": "通过 USB 使用其他安卓手机或 4G 网卡的网络（RNDIS），可选模块，每个机型一个。共享本机网络不需要它。本机一般需要 Android 15 或更高版本",
           "ug": "仅在连接电脑时开启 USB 调试：拔线或接充电器时关闭，接回电脑后若原先开启则自动恢复。可选模块，所有机型通用",
           "rec": "每个内核的配置、导出符号与 KMI 报告", "sum": "所有文件的 SHA256", "file": "| 文件 | 说明 |"},
}


# The OnePlus 16 kernels no phone has started yet. Configs with "bare" are those.
STOCK_BOOT = E("OP16_STOCK_BOOT")
OP16 = {
    "en": ("## 🧪 OnePlus 16 (test build)\n\n> [!CAUTION]\n> **Nobody has confirmed yet that these kernels start on a phone.** You need an unlocked "
           "bootloader and a computer with fastboot.\n\nOnly for the Chinese OnePlus 16 (PYB110) on 17.0.2.301 or 17.0.2.302. `uname -r` must be `%(uname)s`. "
           "The stock kernel plus root, or root and SUSFS, and nothing else: no NoMount, no CVE fixes.\n\n"
           "| File | What it is |\n|---|---|\n"
           "%(rows)s| `boot_…_<manager>_….img` | The same kernels as a boot.img: `fastboot flash boot <file>` |\n"
           "| [%(boot)s](%(dl)s/%(boot)s) | The original kernel, to go back |\n\n"
           "- Back up your data and your own `boot.img` first.\n"
           "- Rooted with AERA, Magisk or KernelSU LKM before? Flash the stock `init_boot` of your firmware first.\n"
           "- Stuck on the logo? Hold Vol Down + Power, then `fastboot flash boot %(boot)s` and `fastboot reboot`.\n"
           "- Once on 302, never flash 301 or older. With gbl-root-hawi, stay on 301.",
           "| `AK3_%s_<manager>_….zip` | Root only, for Kernel Flasher. **Start with this one** |\n",
           "| `AK3_%s_<manager>_….zip` | Root and SUSFS (without SUS_MAP and OPEN_REDIRECT), %s |\n",
           "**OnePlus 16:** test build, further down"),
    "zh": ("**一加 16（测试版）**：尚无人确认这些内核能在手机上启动。仅适用于国行 PYB110，系统 17.0.2.301 或 17.0.2.302。需要已解锁的 Bootloader 和装有 fastboot 的电脑。"
           "刷入前请备份数据和自己的 `boot.img`。%(rows)s或对应的 `boot_….img`；如无法开机，按住音量下 + 电源键，执行 "
           "`fastboot flash boot %(boot)s`。升级到 302 后切勿刷回 301。",
           "先刷仅 root 的 `AK3_%s_…` ", "请刷入 root 与 SUSFS 的 `AK3_%s_…` "),
}


def on(v):
    return v is True or str(v).lower() == "true"


def zips():
    out = []
    for f in sorted(glob.glob(ART + "/AK3_*.zip")):
        z = os.path.basename(f)[:-4]
        p = z[4:].split("_")
        kv = ""
        try:
            with zipfile.ZipFile(f) as zf:
                n = next((n for n in zf.namelist() if re.fullmatch(r"[^/]+_A1[0-9]\.txt", n)), None)
                kv = zf.read(n).decode().split("\n", 1)[0].strip() if n else ""
        except (OSError, zipfile.BadZipFile):
            pass
        out.append({"zip": z, "model": p[0], "kv": kv, "tag": p[1] if len(p) > 1 else "", "ver": p[2] if len(p) > 2 else ""})
    return out


def phones(covers):
    """"OnePlus 13, OnePlus 13T, OPPO Find N5" -> one line per brand: "OnePlus 13, 13T<br>OPPO Find N5"."""
    brands = {}
    for n in re.split(r", (?![^(]*\))", covers):
        brand, _, rest = n.partition(" ")
        brands.setdefault(brand, []).append(rest)
    return "<br>".join("%s %s" % (b, ", ".join(names)) for b, names in brands.items())


def older_build(apk, driver):
    """The build an attached manager APK carries, when it is not the driver's own."""
    m = re.search(r"_(\d{4,})(?:_normal|-release)\.apk$", apk)
    return m.group(1) if m and driver.isdigit() and m.group(1) != driver else ""


def doc(path, text):
    return " · [%s](%s/blob/%s/%s)" % (text, BASE, DOC_REF, path) if os.path.exists(path) else ""


def mlgo_clang(c):
    if c.get("zyc_compiler"):
        return True
    m = re.search(r"clang-r(\d+)", c.get("c_compiler") or "")
    return bool(m) and int(m.group(1)) >= 510928


def build_rows(lang, ver):
    t = T[lang]
    ref, sha = E("RN_KSU_REF"), E("RN_KSU_RESOLVED_HASH")
    rootv = ("`%s`" % ref) if re.fullmatch(r"[0-9a-f]{40}", ref) else "`%s` @ `%s`" % (ref, sha[:8] or "?")
    mod = E("MOD_VER")
    rows = ["| | |", "|---|---|", "| %s | %s · %s |" % (ROOT, rootv, ver),
            "| NoMount | %s%s |" % (E("NOMOUNT_VERSION"), " · Suite " + mod if mod else ""),
            "| SUSFS | %s |" % (E("SUSFS_VER") or E("RN_SUSFS_PER") or t["susfs_off"])]
    if E("RN_CVE_PER"):
        rows.append("| %s | %s%s |" % (t["cve"], E("RN_CVE_PER"), doc("docs/cve.md", t["list"])))
    sched = []
    if on(E("RN_ENABLE_BORE")):
        sched.append("BORE" if on(E("RN_BORE_DEFAULT_ON")) else t["bore_off"])
    if on(E("RN_ENABLE_ADIOS")):
        sched.append(("ADIOS " + E("RN_ADIOS_VER")).strip() + t["adios"] + (t["bfq"] if bfq() else ""))
    if sched:
        rows.append("| %s | %s |" % (t["sched"], " · ".join(sched)))
    rows += ["| %s | %s |" % (t["every"], t["every_v"]),
             "| %s | %s%s |" % (t["opt"], t["opt_v"] % E("RN_OPTIMIZE_LEVEL", "O2"), doc("docs/features.md", t["notes"]))]
    if on(E("RN_DEBUG")):
        rows.append("| %s | %s |" % (t["debug"], t["debug_v"]))
    date = E("RN_RUN_DATE") or subprocess.run(["date", "-u", "+%Y-%m-%d %H:%M UTC"], capture_output=True, text=True).stdout.strip()
    built = E("GITHUB_SHA")
    rows.append("| %s | [`%s`](%s/commit/%s) · %s |" % (t["commit"], built[:7], BASE, built, date))
    return rows


def bfq():
    with open(ART + "/matrix.json") as f:
        return any(c.get("kernel_version") in ("5.10", "5.15") for c in json.load(f))


def joined(lang, items):
    t = T[lang]
    return t["and"].join([t["sep"].join(items[:-1]), items[-1]]) if len(items) > 1 else "".join(items)


def contents(lang, configs):
    """What the first sentence says is in every kernel, from the same flags as the tables."""
    out = [("SUSFS " + E("SUSFS_VER")).strip()] if E("SUSFS_VER") or E("RN_SUSFS_PER") else []
    out += [n for n, k in (("BORE", "RN_ENABLE_BORE"), ("ADIOS", "RN_ENABLE_ADIOS")) if on(E(k))]
    if configs and all(on(c.get("bbr3")) for c in configs):
        out.append("BBRv3")
    per = dict(p.split(": ") for p in E("RN_CVE_PER").split(" · ") if p)
    n = sorted(int(per.get(str(c.get("kernel_version")), 0)) for c in configs)
    if n and n[-1]:
        out.append(T[lang]["cves"] % n[0] if n[0] == n[-1] else T[lang]["cves_per"] % (n[0], n[-1]))
    return joined(lang, out)


def nomount_line(lang, configs):
    if not any(on(c.get("NMS")) for c in configs):
        return ""
    return {"en": " NoMount is built in and stays off until you install its module.", "zh": "内核内置 NoMount，未安装其模块时不会启用。"}[lang]


def steps(lang, *items):
    return "<br>".join("%d. %s" % (i, s) for i, s in enumerate((s for s in items if s), 1))


STAR = {"en": "If these kernels work well on your phone, a ⭐ star on [this repo](%s) helps other people find them. Telling a friend helps too. Thank you!" % BASE,
        "zh": "如果这些内核在你的手机上运行良好，欢迎给[本仓库](%s)点个 ⭐ Star，让更多人能找到它们。推荐给朋友也很有帮助。谢谢！" % BASE}
REBOOT = {"en": "Reboot, open the manager, reboot again",
          "zh": "重启，打开管理器，再重启一次"}
# The form asks for the phone, firmware, manager and file. Short, for the 10000 characters of the releases page.
REPORT = {"en": "**Works? Bootloops? [Press here to tell us](%s/issues/new?template=test.yml)** with your phone model." % BASE,
          "zh": "**刷过了吗？[点此反馈](%s/issues/new?template=test.yml)**，无论正常还是无限重启。请写明机型、完整系统版本号、root 管理器和 ZIP 文件名。" % BASE}
BACKUP = {"en": "Save your stock `boot.img` and `uname -a` on a computer, and again after every OTA",
          "zh": "将原厂 `boot.img` 与 `uname -a` 保存到电脑，每次 OTA 后重新保存"}
BANNER = {"en": "Set your stock banner with `ksu_susfs set_uname` ([per-device strings](%s))",
          "zh": "用 `ksu_susfs set_uname` 设置原厂版本信息（[各机型字符串](%s)）"}


def codegen(c, key):
    """False when a build record says this kernel was built without it."""
    lines = []
    for f in glob.glob("records/%s_*/codegen.txt" % c.get("model")):
        with open(f) as fh:
            lines += fh.read().split()
    return key + "=false" not in lines


def features(c, susfs):
    br, kver = c.get("branch", ""), str(c.get("kernel_version", ""))
    return {"susfs": bool(susfs), "nms": on(c.get("NMS")), "vpnhide": on(c.get("vpnhide")), "hmbird": on(c.get("hmbird")),
            "bbr": on(c.get("bbr")) or on(c.get("bbr3")), "bbg": on(c.get("bbg")), "ttl": on(c.get("ttl")),
            "ip_set": on(c.get("ip_set")), "ds": on(c.get("ds")),
            "ntsync": on(c.get("ntsync")), "controllers": on(c.get("controllers")), "big_iso": on(c.get("big_iso")),
            "bore": on(E("RN_ENABLE_BORE")), "adios": on(E("RN_ENABLE_ADIOS")),
            "afdo": on(E("RN_ENABLE_AFDO")) and kver != "6.6" and br in AFDO_BRANCHES and codegen(c, "afdo"),
            "mlgo": on(E("RN_ENABLE_MLGO")) and mlgo_clang(c) and codegen(c, "mlgo"), "oryon": br in ORYON_BRANCHES}


def uname_of(d):
    """The `uname -r` pattern of the phones a one-per-KMI kernel is for."""
    m = re.fullmatch(r"(android\d+)-(\d+\.\d+)(?:\.\d+)?", d["kv"])
    gen = re.search(r"GEN(\d+)$", d["model"])
    return "%s.*-%s-%s*" % (m.group(2), m.group(1), gen.group(1) + "-" if gen else "") if m else d["kv"]


def chip(d):
    """The two 6.1 kernels have the same pattern."""
    return "" if "-6.1." not in d["kv"] else " (MediaTek)" if d["model"].endswith("-MTK") else " (Snapdragon)"


def notes():
    matrix = json.load(open(ART + "/matrix.json"))
    by = {c.get("model"): c for c in matrix}
    devs, bare = split_bare(zips(), by)
    if not devs:
        sys.exit("no AK3 zips besides the test kernels")
    susfs = E("SUSFS_VER") or E("RN_SUSFS_PER")
    built = [by[m] for m in sorted({d["model"] for d in devs}) if m in by]
    rows, fw, used = [], [], set()
    for d in sorted(devs, key=lambda d: [int(x) for x in re.findall(r"\d+", d["model"] + "_" + d["kv"])]):
        full_kv = d["kv"].split("-", 1)[-1]
        c = by.get("%s-%s" % (d["model"], full_kv)) or by.get(d["model"]) or {}
        f = features(c, susfs)
        icons = [i for k, i in ICONS if f[k]]
        used.update(icons)
        cell = "<br>".join("   ".join(icons[i:i + 4]) for i in range(0, len(icons), 4)) or "–"
        covers = c.get("covers") or "-"
        link = "[%s](%s/%s.zip)" % (d["model"], DL, d["zip"]) + ("<br><sub>%s</sub>" % phones(covers) if covers != "-" else "")
        banner = "%s-%s-%s" % (full_kv, d["kv"].split("-")[0], c["uname"]) if c.get("uname") else "n/a"
        if c.get("stock_release") and c.get("stock_release") != "-":
            banner = c["stock_release"]
        if banner != "n/a":
            fw.append("%s|%s|%s|%s" % (banner, d["kv"], d["model"], covers))
        kv_col, match = d["kv"], banner
        m = re.fullmatch(r"(android\d+)-(\d+\.\d+)(?:\.\d+)?", d["kv"])
        if KMI and m:
            gen = re.search(r"GEN(\d+)$", d["model"])
            kv_col = "%s-%s%s" % (m.group(1), m.group(2), " GEN" + gen.group(1) if gen else "")
            match = uname_of(d)
        rows.append("| %s | %s | `%s`%s | %s |" % (link, kv_col, match, chip(d) if KMI else "", cell))

    n = len(devs)
    ver = devs[0]["ver"]
    cl = E("RN_CHANGELOG")
    cl = cl if cl and os.path.exists(cl) and os.path.getsize(cl) else ""
    note = subprocess.run([sys.executable, ".github/scripts/firmware_note.py"] + fw, capture_output=True, text=True).stdout.strip()
    readme_zh = "%s/blob/%s/README_zh.md" % (BASE, DOC_REF) if os.path.exists("README_zh.md") else BASE + "#readme"

    UNAME = "%s/blob/%s/docs/uname.md" % (BASE, DOC_REF)
    out = ["# " + E("RELEASE_TITLE"), ""]
    out += ["%s: %s.%s" %
            ("One kernel per KMI for the OnePlus, OPPO and Realme phones and tablets listed under **Downloads**" if KMI else
             "OnePlus kernels for OxygenOS and ColorOS 16 and 17",
             ", ".join(x for x in (ROOT + " root", contents("en", built)) if x), nomount_line("en", built)), ""]
    out += ["| ⬇️ Download | 📲 Install |", "|---|---|",
            ("| Your KMI's `AK3_…zip` from **Downloads**<br>One manager APK from **Other files** "
             "| %s<br>Tested phones: [README](%s#readme) |"
             % (steps("en", "Pick the kernel whose `uname -r` matches yours", BACKUP["en"], "Flash the ZIP with [Kernel Flasher](%s)" % KF,
                      "Install the manager APK", REBOOT["en"], BANNER["en"] % UNAME if susfs else ""), BASE)) if KMI else
            "| Your device's `AK3_…zip` from **Downloads**<br>One manager APK from **Other files** "
            "| 1. Flash the ZIP with [Kernel Flasher](%s)<br>2. Install the manager APK<br>3. %s<br>Details: [README](%s#readme) |"
            % (KF, REBOOT["en"], BASE), "", "> [!IMPORTANT]", "> " + REPORT["en"], ""]

    zh = ["<details>", "<summary><b>简体中文</b></summary>", "",
          "%s：%s。%s"
          % ("每个 KMI 一个内核，适用于 **Downloads** 中列出的一加、OPPO 与 Realme 手机与平板" if KMI else "一加内核，适用于 OxygenOS 与 ColorOS 16、17",
             "、".join(x for x in (ROOT + " root", contents("zh", built)) if x), nomount_line("zh", built)), "",
          "| ⬇️ 下载 | 📲 安装 |", "|---|---|",
          ("| 从 **Downloads** 选择你 KMI 的 `AK3_…zip`<br>从下方「其他文件」选择一个管理器 APK "
           "| %s<br>已测试机型：[中文 README](%s) |"
           % (steps("zh", "选择与你的 `uname -r` 匹配的内核", BACKUP["zh"], "用 [Kernel Flasher](%s) 刷入 ZIP" % KF, "安装管理器 APK", REBOOT["zh"],
                    BANNER["zh"] % UNAME if susfs else ""), readme_zh)) if KMI else
          "| 从 **Downloads** 选择你机型的 `AK3_…zip`<br>从下方「其他文件」选择一个管理器 APK "
          "| 1. 用 [Kernel Flasher](%s) 刷入 ZIP<br>2. 安装管理器 APK<br>3. %s<br>详见：[中文 README](%s) |" % (KF, REBOOT["zh"], readme_zh), "", REPORT["zh"], ""]
    if note:
        zh += ["### 🔁 同固件内核", "", "见上方英文表格：表中内核的 `uname -r` 与原厂固件一致，Play Integrity 保持通过。", ""]
    zh += op16("zh", bare, by) + ["### 🧰 其他文件", "", "<!--OTHER_FILES_ZH-->", "", "### 🔧 构建", ""] + build_rows("zh", ver) + ["", STAR["zh"], "", "</details>", ""]
    out += zh

    if cl:
        out += ["## 📝 What changed", "", open(cl, encoding="utf-8").read().strip(), ""]
    if note:
        out += [note, ""]
    out += ["## 🧰 Other files", "", "<!--OTHER_FILES-->", ""]
    out += ["## 📦 Downloads (%d)" % n, "", "<details>", "<summary>Pick your device</summary>", "",
            "**Feature key:** " + " · ".join(i for _, i in ICONS if i in used), "",
            ("| Model | KMI | Your `uname -r` | Features |" if KMI else "| Model | Kernel Version | Must match your `uname -r` | Features |"), "|---|---|---|---|"] + rows + ["", "</details>", ""]
    out += op16("en", bare, by)
    out += ["## 🔧 Build", ""] + build_rows("en", ver) + [""]
    out += ["Credits and full docs: [README](%s#readme)." % BASE, "", STAR["en"]]
    return "\n".join(out) + "\n"


# Combined release: every root manager's build of the same kernels. RN_COMBINED lists the managers
# in column order: [{"name": "KernelSU Next", "tag": "KSUN", "ref": "dev", "sha": "<40 hex>"}, ...].
APK_OF = {"KSUN": r"^KernelSU_Next_", "KSU": r"^KernelSU_(?!Next)", "SUKISU": r"^SukiSU", "BAKASU": r"^BakaSU", "FINASU": r"^FinaSU"}
SHORT = {"KSUN": "KSUN", "KSU": "KSU", "SUKISU": "SukiSU", "BAKASU": "BakaSU", "FINASU": "FinaSU"}
TC = {
    "en": {"intro": "One kernel per KMI and root manager. All %d ZIPs share the same source%s.%s", "in": ", ",
           "dl": "| ⬇️ Download | 📲 Install |", "dl_l": "1. Find your phone and `uname -r` in **Downloads**<br>2. Pick one root manager "
                 "column<br>3. Take its APK from **Root managers**",
           "flash": "Flash the ZIP with [Kernel Flasher](%s)", "apk": "Install the manager APK", "boot": REBOOT["en"], "banner": "Set your stock banner with `ksu_susfs set_uname`",
           "more": "<br>Banners and tested phones: [README](%s)",
           "own": "New manager? Flash its ZIP, then install its APK. Don't let it update past this kernel.",
           "mgrs": "## 👑 Root managers", "mgr_h": "| Manager | Driver | APK | |", "spoof": "Spoofed = random package name. Install one of the two", "none": "Not attached to this release, needs driver %s",
           "same": ", same on all %d", "pick": "Pick your phone"},
    "zh": {"intro": "每个 KMI 一个内核，适用于上方列出的一加、OPPO 与 Realme 手机与平板，并为每个 root 管理器各构建一次。"
                    "全部 %d 个 ZIP 使用相同源码%s。%s", "in": "、",
           "dl": "| ⬇️ 下载 | 📲 安装 |", "dl_l": "1. 在 **Downloads** 中找到与你的机型和 `uname -r` 对应的那一行<br>2. 选择一个 root 管理器列"
                 "<br>3. 从 **Root managers** 取同一列的管理器 APK",
           "flash": "用 [Kernel Flasher](%s) 刷入 ZIP", "apk": "安装同一列的管理器 APK", "boot": REBOOT["zh"], "banner": BANNER["zh"],
           "more": "<br>已测试机型：[中文 README](%s)",
           "own": "要更换管理器，请刷入该管理器对应你 KMI 的 ZIP，再安装其 APK。不要让管理器自动更新到超出本内核的版本。",
           "see": "管理器 APK、其他文件与构建信息见上方的 **Root managers**、**Other files** 与 "
                  "**Build** 表格。"},
}


def split_bare(devs, by):
    """The normal kernels, and the OnePlus 16 ones that get their own section."""
    bare = [d for d in devs if on((by.get(d["model"]) or {}).get("bare"))]
    return [d for d in devs if d not in bare], bare


def op16(lang, bare, by):
    if not bare:
        return []
    c = by[bare[0]["model"]]
    # Either of the two can be picked alone.
    root = next((d["model"] for d in bare if by[d["model"]].get("susfs") == "off"), "")
    susfs = next((d["model"] for d in bare if d["model"] != root), "")
    text = OP16[lang]
    if lang == "en":
        rows = (text[1] % root if root else "") + (text[2] % (susfs, "once the root only one starts" if root else "for Kernel Flasher") if susfs else "")
    else:
        rows = text[1] % root if root else text[2] % susfs
    f = {"uname": "-".join([bare[0]["kv"].split("-", 1)[-1], c["android_version"], c["uname"]]), "rows": rows, "boot": STOCK_BOOT, "dl": DL}
    return [text[0] % f, ""]


def managers():
    listed = json.loads(E("RN_COMBINED", "[]"))
    devs = [d for d in zips() if d["tag"] in {m["tag"] for m in listed}]
    have = {d["tag"]: d["ver"] for d in devs}
    out = []
    for m in listed:
        if m["tag"] in have:
            apks = sorted((os.path.basename(a) for a in glob.glob("managers/*.apk") if re.match(APK_OF.get(m["tag"], "^$"), os.path.basename(a))),
                          key=lambda a: "spoofed" in a)
            out.append(dict(m, ver=have[m["tag"]], apks=apks))
    return devs, out


def mgr_rows(lang, mgrs):
    t = TC[lang]
    rows = [t["mgr_h"], "|---|---|---|---|"]
    for m in mgrs:
        a = m["apks"]
        cell = ("[APK](%s/%s)" % (DL, a[0]) if len(a) == 1 else
                " · ".join("[%s](%s/%s)" % ("spoofed" if "spoofed" in x else "normal", DL, x) for x in a) if a else t["none"] % m["ver"])
        old = older_build(a[0], m["ver"]) if a else ""
        if old:
            cell += "<br>⚠️ " + T[lang]["older"] % (old, m["ver"])
        rows.append("| %s | %s | %s | %s |" % (m["name"], m["ver"], cell, t["spoof"] if len(a) > 1 else ""))
    return rows


def combined_build_rows(lang, mgrs):
    t, tc = T[lang], TC[lang]
    rows = ["| | |", "|---|---|"]
    for m in mgrs:
        ref, sha = m.get("ref", ""), m.get("sha", "")
        rootv = ("`%s`" % ref) if re.fullmatch(r"[0-9a-f]{40}", ref) else "`%s` @ `%s`" % (ref, sha[:8] or "?")
        rows.append("| %s | %s · %s |" % (m["name"], rootv, m["ver"]))
    mod = E("MOD_VER")
    rows += ["| NoMount | %s%s |" % (E("NOMOUNT_VERSION"), " · Suite " + mod if mod else ""),
             "| SUSFS | %s |" % (E("SUSFS_VER") + tc["same"] % len(mgrs) if E("SUSFS_VER") else E("RN_SUSFS_PER") or t["susfs_off"])]
    if E("RN_CVE_PER"):
        rows.append("| %s | %s%s |" % (t["cve"], E("RN_CVE_PER"), doc("docs/cve.md", t["list"])))
    sched = []
    if on(E("RN_ENABLE_BORE")):
        sched.append("BORE" if on(E("RN_BORE_DEFAULT_ON")) else t["bore_off"])
    if on(E("RN_ENABLE_ADIOS")):
        sched.append(("ADIOS " + E("RN_ADIOS_VER")).strip() + t["adios"] + (t["bfq"] if bfq() else ""))
    if sched:
        rows.append("| %s | %s |" % (t["sched"], " · ".join(sched)))
    rows += ["| %s | %s |" % (t["every"], t["every_v"]),
             "| %s | %s%s |" % (t["opt"], t["opt_v"] % E("RN_OPTIMIZE_LEVEL", "O2"), doc("docs/features.md", t["notes"]))]
    date = E("RN_RUN_DATE") or subprocess.run(["date", "-u", "+%Y-%m-%d %H:%M UTC"], capture_output=True, text=True).stdout.strip()
    built = E("GITHUB_SHA")
    rows.append("| %s | [`%s`](%s/commit/%s) · %s |" % (t["commit"], built[:7], BASE, built, date))
    return rows


def combined_notes():
    by = {c.get("model"): c for c in json.load(open(ART + "/matrix.json"))}
    devs, mgrs = managers()
    devs, bare = split_bare(devs, by)
    if not mgrs or not devs:
        sys.exit("no AK3 zips for the managers in RN_COMBINED besides the test kernels")
    susfs = E("SUSFS_VER") or E("RN_SUSFS_PER")
    kernels, seen = [], set()
    for d in sorted(devs, key=lambda d: [int(x) for x in re.findall(r"\d+", d["model"] + "_" + d["kv"])]):
        if d["model"] not in seen:
            seen.add(d["model"]); kernels.append(d)
    have = {(d["model"], d["tag"]): d for d in devs}
    n = len(devs)
    built = [by[k["model"]] for k in kernels if k["model"] in by]
    UNAME = "%s/blob/%s/docs/uname.md" % (BASE, DOC_REF)
    readme_zh = "%s/blob/%s/README_zh.md" % (BASE, DOC_REF) if os.path.exists("README_zh.md") else BASE + "#readme"

    def head(lang, readme):
        t = TC[lang]
        what = contents(lang, built)
        how = steps(lang, BACKUP[lang], t["flash"] % KF, t["apk"], t["boot"], (t["banner"] % UNAME if "%s" in t["banner"] else t["banner"]) if susfs else "")
        return [t["intro"] % (n, t["in"] + what if what else "", nomount_line(lang, built)), "",
                t["dl"], "|---|---|", "| %s | %s |" % (t["dl_l"], how + t["more"] % readme), ""]

    out = ["# " + E("RELEASE_TITLE"), ""] + head("en", BASE + "#readme")
    out += ["> [!IMPORTANT]", "> " + REPORT["en"], ">", "> " + TC["en"]["own"], ""]

    rows, feats = [], {k["model"]: features(by.get(k["model"]) or {}, susfs) for k in kernels}
    # Listed once above the table; the column keeps what differs. GitHub's releases page
    # cuts the notes at 10000 characters.
    shared = [i for key, i in ICONS if all(f[key] for f in feats.values())]
    some = [i for key, i in ICONS if i not in shared and any(f[key] for f in feats.values())]
    for k in kernels:
        c = by.get(k["model"]) or {}
        icons = [i.split(" ", 1)[0] for key, i in ICONS if i in some and feats[k["model"]][key]]
        covers = c.get("covers") or ""
        cells = ["[%s](%s/%s.zip)" % (have[(k["model"], g["tag"])]["ver"], DL, have[(k["model"], g["tag"])]["zip"])
                 if (k["model"], g["tag"]) in have else "–" for g in mgrs]
        rows.append("| %s%s | `%s`%s | %s | %s |" % (k["model"], "<br><sub>%s</sub>" % phones(covers) if covers else "", uname_of(k), chip(k),
                                                  " | ".join(cells), " ".join(icons) or "–"))
    out += ["## 📦 Downloads (%d)" % n, ""] + ([OP16["en"][3], ""] if bare else []) + ["<details open>", "<summary>%s</summary>" % TC["en"]["pick"], "",
            "**Every kernel:** " + " · ".join(shared), ""] + (["**Some:** " + " · ".join(some), ""] if some else []) + [
            "| Model | Your `uname -r` | " + " | ".join(SHORT.get(g["tag"], g["tag"]) for g in mgrs) + " | Also |",
            "|---|---|" + "---|" * len(mgrs) + "---|"] + rows + ["", "</details>", ""]
    # Five managers leave no room for it before the cut.
    files, late = ["## 🧰 Other files", "", "<!--OTHER_FILES-->", ""], len(mgrs) > 4
    out += [TC["en"]["mgrs"], ""] + mgr_rows("en", mgrs) + [""] + ([] if late else files)
    cl = E("RN_CHANGELOG")
    if cl and os.path.exists(cl) and os.path.getsize(cl):
        out += ["## 📝 What changed", "", open(cl, encoding="utf-8").read().strip(), ""]
    out += ["<details>", "<summary><b>简体中文</b></summary>", ""] + head("zh", readme_zh) + [REPORT["zh"], "", TC["zh"]["own"], "", TC["zh"]["see"], ""]
    out += op16("zh", bare, by) + [STAR["zh"], "", "</details>", ""] + op16("en", bare, by)
    # Last, so a cut on the releases page only hits this table.
    out += (files if late else []) + ["## 🔧 Build", ""] + combined_build_rows("en", mgrs) + ["", STAR["en"]]
    return "\n".join(out) + "\n"


def file_rows(lang):
    t = T[lang]
    combined = bool(E("RN_COMBINED"))
    # A combined release lists its APKs under Root managers instead.
    apks = [] if combined else sorted(os.path.basename(a) for a in glob.glob("managers/*.apk"))
    rows = [t["file"], "|---|---|"]
    driver = (zips() or [{"ver": "?"}])[0]["ver"]
    both = any("spoofed" in a for a in apks) and any("spoofed" not in a for a in apks)
    for a in sorted(apks, key=lambda a: "spoofed" in a):
        what = (t["spoof"] + (t["one"] if both else "")) if "spoofed" in a else t["mgr"]
        old = older_build(a, driver)
        if old:
            what += "<br>⚠️ " + t["older"] % (old, driver)
        rows.append("| [%s](%s/%s) | %s |" % (a, DL, a, what))
    if not apks and not combined:
        rows.append("| " + t["nomgr"] % ((driver, ROOT, E("RN_MGR_RELEASES")) if lang == "en" else (ROOT, E("RN_MGR_RELEASES"), driver)) + " |")
    ma = E("MOD_ASSET")
    if ma:
        url = "%s/%s" % (DL, ma) if on(E("MOD_MIRRORED")) else E("MOD_URL")
        rows.append("| [%s](%s) | %s |" % (ma, url, t["nms"]))
    sa = E("SUSFS_MOD_ASSET")
    if sa:
        url = "%s/%s" % (DL, sa) if on(E("SUSFS_MOD_MIRRORED")) else E("SUSFS_MOD_URL")
        baka = "BakaSU" in E("RN_ROOT_NAME")
        rows.append("| [%s](%s) | %s |" % (sa, url, t["susfs_mod"] + (t["susfs_baka"] if baka else "")))
    if glob.glob(ART + "/ReKernel_*.zip"):
        rows.append("| `ReKernel_<device>_….zip` | %s |" % t["rk"])
    if glob.glob(ART + "/AmneziaWG_*.zip"):
        rows.append("| `AmneziaWG_<device>_….zip` | %s |" % t["awg"])
    if glob.glob(ART + "/UsbTether_*.zip"):
        rows.append("| `UsbTether_<device>_….zip` | %s |" % t["ut"])
    for f in glob.glob(ART + "/UsbAdbGate_*.zip"):
        z = os.path.basename(f)
        rows.append("| [%s](%s/%s) | %s |" % (z, DL, z, t["ug"]))
    if os.path.exists("00_BUILD_RECORDS.zip"):
        rows.append("| `00_BUILD_RECORDS.zip` | %s |" % t["rec"])
    if os.path.exists("00_CHECKSUMS.txt"):
        rows.append("| `00_CHECKSUMS.txt` | %s |" % t["sum"])
    return "\n".join(rows)


def other_files(path):
    t = open(path, encoding="utf-8").read()
    t = t.replace("<!--OTHER_FILES-->", file_rows("en")).replace("<!--OTHER_FILES_ZH-->", file_rows("zh"))
    open(path, "w", encoding="utf-8").write(t)
    print(t)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--other-files":
        other_files(sys.argv[2])
    else:
        sys.stdout.write(combined_notes() if E("RN_COMBINED") else notes())
