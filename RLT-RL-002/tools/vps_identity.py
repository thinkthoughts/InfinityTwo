"""Backend identities recorded in the independently accepted 001B-D2 VPS archive. python3 -I vps_identity.py ARCHIVE.tar.gz"""
import gzip, hashlib, io, json, sys, tarfile
b = open(sys.argv[1], "rb").read(); t = tarfile.open(fileobj=io.BytesIO(b))
m = next(x for x in t.getmembers() if x.name.endswith("replay/replay.json.gz")); s = next(x for x in t.getmembers() if x.name.endswith("SHA256SUMS"))
print(json.dumps(dict(archive_sha256=hashlib.sha256(b).hexdigest(), manifest_sha256=hashlib.sha256(t.extractfile(s).read()).hexdigest(),
                      identities=json.loads(gzip.decompress(t.extractfile(m).read()))["identities"]), indent=1))
