#!/usr/bin/env python3
"""
Applies Simple-WSA GPL-2.0 source modifications to an upstream checkout of
microsoft/WSA-Linux-Kernel (tag: android-lts/latte-2/5.15.104.4).
"""
from pathlib import Path


def main() -> None:
    # 1. mm/mmap.c: pure-64 mmap_rnd_compat_bits sysctl backing variables
    mmap_c = Path("mm/mmap.c")
    s = mmap_c.read_text(encoding="utf-8")
    old_mmap = """#ifdef CONFIG_HAVE_ARCH_MMAP_RND_COMPAT_BITS
const int mmap_rnd_compat_bits_min = CONFIG_ARCH_MMAP_RND_COMPAT_BITS_MIN;
const int mmap_rnd_compat_bits_max = CONFIG_ARCH_MMAP_RND_COMPAT_BITS_MAX;
int mmap_rnd_compat_bits __read_mostly = CONFIG_ARCH_MMAP_RND_COMPAT_BITS;
#endif"""
    new_mmap = """#ifdef CONFIG_HAVE_ARCH_MMAP_RND_COMPAT_BITS
const int mmap_rnd_compat_bits_min = CONFIG_ARCH_MMAP_RND_COMPAT_BITS_MIN;
const int mmap_rnd_compat_bits_max = CONFIG_ARCH_MMAP_RND_COMPAT_BITS_MAX;
int mmap_rnd_compat_bits __read_mostly = CONFIG_ARCH_MMAP_RND_COMPAT_BITS;
#else
const int mmap_rnd_compat_bits_min = 11;
const int mmap_rnd_compat_bits_max = 16;
int mmap_rnd_compat_bits __read_mostly = 16;
#endif"""
    if old_mmap in s and "#else\nconst int mmap_rnd_compat_bits_min = 11;" not in s:
        mmap_c.write_text(s.replace(old_mmap, new_mmap, 1), encoding="utf-8")
        print("[OK] Patched mm/mmap.c")

    # 2. kernel/sysctl.c: expose /proc/sys/vm/mmap_rnd_compat_bits when CONFIG_COMPAT=n
    sysctl_c = Path("kernel/sysctl.c")
    s2 = sysctl_c.read_text(encoding="utf-8")
    old_sysctl = """#ifdef CONFIG_HAVE_ARCH_MMAP_RND_COMPAT_BITS
\t{
\t\t.procname\t= "mmap_rnd_compat_bits",
\t\t.data\t\t= &mmap_rnd_compat_bits,
\t\t.maxlen\t\t= sizeof(mmap_rnd_compat_bits),
\t\t.mode\t\t= 0600,
\t\t.proc_handler\t= proc_dointvec_minmax,
\t\t.extra1\t\t= (void *)&mmap_rnd_compat_bits_min,
\t\t.extra2\t\t= (void *)&mmap_rnd_compat_bits_max,
\t},
#endif"""
    new_sysctl = """\t{
\t\t.procname\t= "mmap_rnd_compat_bits",
\t\t.data\t\t= &mmap_rnd_compat_bits,
\t\t.maxlen\t\t= sizeof(mmap_rnd_compat_bits),
\t\t.mode\t\t= 0600,
\t\t.proc_handler\t= proc_dointvec_minmax,
\t\t.extra1\t\t= (void *)&mmap_rnd_compat_bits_min,
\t\t.extra2\t\t= (void *)&mmap_rnd_compat_bits_max,
\t},"""
    if old_sysctl in s2:
        s2 = s2.replace(old_sysctl, new_sysctl, 1)
        s2 = (
            "#ifndef CONFIG_HAVE_ARCH_MMAP_RND_COMPAT_BITS\n"
            "extern const int mmap_rnd_compat_bits_min;\n"
            "extern const int mmap_rnd_compat_bits_max;\n"
            "extern int mmap_rnd_compat_bits;\n"
            "#endif\n" + s2
        )
        sysctl_c.write_text(s2, encoding="utf-8")
        print("[OK] Patched kernel/sysctl.c")

    # 3. mm/truncate.c: clean disk-backed mapped file page eviction during drop_caches=3
    trunc_c = Path("mm/truncate.c")
    st = trunc_c.read_text(encoding="utf-8")
    old_trunc = """int invalidate_inode_page(struct page *page)
{
\tstruct address_space *mapping = page_mapping(page);
\tif (!mapping)
\t\treturn 0;
\tif (PageDirty(page) || PageWriteback(page))
\t\treturn 0;
\tif (page_mapped(page))
\t\treturn 0;
\treturn invalidate_complete_page(mapping, page);
}"""
    new_trunc = """int invalidate_inode_page(struct page *page)
{
\tstruct address_space *mapping = page_mapping(page);
\tif (!mapping)
\t\treturn 0;
\tif (PageDirty(page) || PageWriteback(page))
\t\treturn 0;
\tif (PageUnevictable(page) || PageMlocked(page) || PageSwapBacked(page))
\t\treturn 0;
\tif (page_mapped(page)) {
\t\tunmap_mapping_page(page);
\t\tif (page_mapped(page))
\t\t\treturn 0;
\t}
\treturn invalidate_complete_page(mapping, page);
}"""
    if old_trunc in st:
        trunc_c.write_text(st.replace(old_trunc, new_trunc, 1), encoding="utf-8")
        print("[OK] Patched mm/truncate.c")

    # 4. net/ipv4/tcp.c & net/ipv4/tcp_ipv4.c: 256KB default / 16MB max buffers, TFO=3
    tcp_c = Path("net/ipv4/tcp.c")
    tc = tcp_c.read_text(encoding="utf-8")
    old_tcp = """\tmax_wshare = min(4UL*1024*1024, limit);
\tmax_rshare = min(6UL*1024*1024, limit);

\tinit_net.ipv4.sysctl_tcp_wmem[0] = SK_MEM_QUANTUM;
\tinit_net.ipv4.sysctl_tcp_wmem[1] = 16*1024;
\tinit_net.ipv4.sysctl_tcp_wmem[2] = max(64*1024, max_wshare);

\tinit_net.ipv4.sysctl_tcp_rmem[0] = SK_MEM_QUANTUM;
\tinit_net.ipv4.sysctl_tcp_rmem[1] = 131072;
\tinit_net.ipv4.sysctl_tcp_rmem[2] = max(131072, max_rshare);"""
    new_tcp = """\tmax_wshare = 16UL*1024*1024;
\tmax_rshare = 16UL*1024*1024;

\tinit_net.ipv4.sysctl_tcp_wmem[0] = SK_MEM_QUANTUM;
\tinit_net.ipv4.sysctl_tcp_wmem[1] = 262144;
\tinit_net.ipv4.sysctl_tcp_wmem[2] = max_wshare;

\tinit_net.ipv4.sysctl_tcp_rmem[0] = SK_MEM_QUANTUM;
\tinit_net.ipv4.sysctl_tcp_rmem[1] = 262144;
\tinit_net.ipv4.sysctl_tcp_rmem[2] = max_rshare;"""
    if old_tcp in tc:
        tcp_c.write_text(tc.replace(old_tcp, new_tcp, 1), encoding="utf-8")
        print("[OK] Patched net/ipv4/tcp.c")

    tcp_ipv4_c = Path("net/ipv4/tcp_ipv4.c")
    t4 = tcp_ipv4_c.read_text(encoding="utf-8")
    t4_new = t4.replace(
        "net->ipv4.sysctl_tcp_slow_start_after_idle = 1;",
        "net->ipv4.sysctl_tcp_slow_start_after_idle = 0;",
    ).replace(
        "net->ipv4.sysctl_tcp_fastopen = TFO_CLIENT_ENABLE;",
        "net->ipv4.sysctl_tcp_fastopen = 3;",
    )
    if t4_new != t4:
        tcp_ipv4_c.write_text(t4_new, encoding="utf-8")
        print("[OK] Patched net/ipv4/tcp_ipv4.c")


if __name__ == "__main__":
    main()
