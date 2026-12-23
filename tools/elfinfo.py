import struct, sys

p = sys.argv[1]
with open(p, "rb") as f:
    h = f.read(64)
print("magic", h[:4], "class", h[4], "data", h[5])
e_type, e_machine, e_version, e_entry, e_phoff, e_shoff, e_flags, e_ehsize, e_phentsize, e_phnum = struct.unpack_from("<HHIQQQIHHH", h, 16)
print("e_type", e_type, "e_machine", e_machine, "entry", hex(e_entry), "phnum", e_phnum)
with open(p, "rb") as f:
    f.seek(e_phoff)
    ph = f.read(e_phentsize * e_phnum)
interp = None
for i in range(e_phnum):
    p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from("<IIQQQQQQ", ph, i * e_phentsize)
    if p_type == 3:
        interp = p_offset
    print(i, "type", p_type, "flags", hex(p_flags), "off", p_offset, "filesz", p_filesz)
if interp is not None:
    with open(p, "rb") as f:
        f.seek(interp); print("interp:", f.read(200).split(b"\0")[0])
else:
    print("no PT_INTERP: static executable")
