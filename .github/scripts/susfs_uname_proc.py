#!/usr/bin/env python3
"""Route /proc/version and kernel.osrelease/kernel.version through susfs_spoof_uname().

SUSFS only spoofs newuname(). Kernels shared by several firmwares need all three
readers to agree once the SUSFS module sets the device's own release/version.
Usage: susfs_uname_proc.py <kernel tree>
"""
import pathlib
import sys

DECL = """
#ifdef CONFIG_KSU_SUSFS_SPOOF_UNAME
#include <linux/jump_label.h>
extern struct static_key_false susfs_is_uname_spoof_buffer_set;
extern void susfs_spoof_uname(struct new_utsname *tmp);
#endif
"""

VERSION_OLD = """static int version_proc_show(struct seq_file *m, void *v)
{
"""
VERSION_NEW = VERSION_OLD + """#ifdef CONFIG_KSU_SUSFS_SPOOF_UNAME
	if (static_branch_likely(&susfs_is_uname_spoof_buffer_set)) {
		struct new_utsname tmp;

		memcpy(&tmp, utsname(), sizeof(tmp));
		susfs_spoof_uname(&tmp);
		seq_printf(m, linux_proc_banner, tmp.sysname, tmp.release, tmp.version);
		return 0;
	}
#endif
"""

SYSCTL_OLD = """	memcpy(tmp_data, get_uts(table), sizeof(tmp_data));
"""
SYSCTL_NEW = SYSCTL_OLD + """#ifdef CONFIG_KSU_SUSFS_SPOOF_UNAME
	if (!write && static_branch_likely(&susfs_is_uname_spoof_buffer_set) &&
	    (table->data == init_uts_ns.name.release ||
	     table->data == init_uts_ns.name.version)) {
		struct new_utsname s;

		susfs_spoof_uname(&s);
		strscpy(tmp_data, table->data == init_uts_ns.name.release ?
			s.release : s.version, sizeof(tmp_data));
	}
#endif
"""


def patch(path, anchor_inc, old, new):
    src = path.read_text()
    if "susfs_spoof_uname" in src:
        print(f"{path}: already routed")
        return
    for a in (anchor_inc, old):
        if src.count(a) != 1:
            sys.exit(f"::error::{path}: anchor not found once: {a.strip()!r}")
    src = src.replace(anchor_inc, anchor_inc + DECL).replace(old, new)
    path.write_text(src)
    print(f"{path}: routed through susfs_spoof_uname")


root = pathlib.Path(sys.argv[1])
patch(root / "fs/proc/version.c", "#include <linux/utsname.h>\n", VERSION_OLD, VERSION_NEW)
patch(root / "kernel/utsname_sysctl.c", "#include <linux/utsname.h>\n", SYSCTL_OLD, SYSCTL_NEW)
