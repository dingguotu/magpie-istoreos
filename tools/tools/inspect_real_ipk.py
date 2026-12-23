import tarfile, io

p = r"D:\Documents\deepseek-harness\default-workspace\magpie-istoreos\src\dnsmasq_2.93-r1_x86_64.ipk"
o = tarfile.open(p, "r:gz")
print([(m.name, m.size) for m in o.getmembers()])
c = tarfile.open(fileobj=io.BytesIO(o.extractfile("./control.tar.gz").read()), mode="r:gz")
print([(m.name, m.size, oct(m.mode)) for m in c.getmembers()])
print(c.extractfile("./control").read().decode()[:1500])
for n in c.getnames():
    if n not in ("./control",):
        m = c.getmember(n)
        if not m.isfile():
            continue
        print("---", n)
        print(c.extractfile(n).read().decode("utf8", "replace")[:1000])
d = tarfile.open(fileobj=io.BytesIO(o.extractfile("./data.tar.gz").read()), mode="r:gz")
print("data total bytes:", sum(m.size for m in d.getmembers() if m.isfile()), "entries", len(d.getmembers()))
