import struct
import sys

PT_LOAD, PT_DYNAMIC, PT_INTERP = 1, 2, 3
DT_NEEDED, DT_STRTAB, DT_STRSZ, DT_RPATH, DT_RUNPATH = 1, 5, 10, 15, 29


def parse(p):
    with open(p, "rb") as f:
        d = f.read()
    if d[:4] != b"\x7fELF":
        raise SystemExit("not ELF: " + p)
    if d[4] != 2 or d[5] != 1:
        raise SystemExit("only ELF64 little-endian: " + p)
    (e_type, e_machine, _v, _entry, e_phoff, _shoff, _fl, _ehs, e_phentsize, e_phnum) = struct.unpack_from("<HHIQQQIHHH", d, 16)
    phs = []
    for i in range(e_phnum):
        t, _flags, off, vaddr, _pa, filesz, _ms, _al = struct.unpack_from("<IIQQQQQQ", d, e_phoff + i * e_phentsize)
        phs.append((t, off, vaddr, filesz))

    interp = None
    for t, off, _va, sz in phs:
        if t == PT_INTERP:
            interp = d[off:off + sz].split(b"\0")[0].decode("utf-8", "replace")

    print("file    :", p)
    print("type    :", {2: "EXEC", 3: "DYN (PIE)"}.get(e_type, e_type), "machine", e_machine)
    print("interp  :", interp or "(none: static)")

    dyn = [x for x in phs if x[0] == PT_DYNAMIC]
    if not dyn:
        print("dynamic : none (fully static)")
        return

    _t, off, _va, sz = dyn[0]
    ents = []
    for i in range(sz // 16):
        tag, val = struct.unpack_from("<qQ", d, off + i * 16)
        if tag == 0:
            break
        ents.append((tag, val))
    tags = dict(ents)

    def v2o(va):
        for t, o, vaddr, fsz in phs:
            if t == PT_LOAD and vaddr <= va < vaddr + fsz:
                return o + (va - vaddr)
        return None

    strtab = tags.get(DT_STRTAB)
    strsz = tags.get(DT_STRSZ, 0)
    so = v2o(strtab) if strtab is not None else None
    needed = []
    runpath = None
    if so is not None:
        def s(o):
            if o >= strsz:
                return "<bad>"
            end = d.index(b"\0", so + o)
            return d[so + o:end].decode("utf-8", "replace")

        needed = [s(v) for tag, v in ents if tag == DT_NEEDED]
        for tag, v in ents:
            if tag in (DT_RPATH, DT_RUNPATH):
                runpath = s(v)
    print("dynamic : present")
    print("needed  :", needed or "[]")
    print("runpath :", runpath or "")


if __name__ == "__main__":
    for a in sys.argv[1:]:
        parse(a)
