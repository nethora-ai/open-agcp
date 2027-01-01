import hashlib, json

def sha(b):
    return "sha256:" + hashlib.sha256(b).hexdigest()

# For this ASCII-only fixture JCS equals sorted compact JSON.
def jcs_fixture(x):
    return json.dumps(x, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")

files = {"SKILL.md": b"---\nname: hello\ndescription: Fixture skill.\n---\nHello.\n"}
archive = bytearray()
for path, data in sorted(files.items()):
    h = bytearray(512)
    def octal(offset, width, n):
        h[offset:offset+width] = format(n, "0%do" % (width-1)).encode() + b"\0"
    name = path.encode("ascii")
    h[:len(name)] = name
    for offset, width, n in [(100,8,0o644),(108,8,0),(116,8,0),
                             (124,12,len(data)),(136,12,0),
                             (329,8,0),(337,8,0)]:
        octal(offset,width,n)
    h[148:156] = b"        "
    h[156] = ord("0")
    h[257:263] = b"ustar\0"
    h[263:265] = b"00"
    h[148:156] = ("%06o" % sum(h)).encode() + b"\0 "
    archive += h + data + bytes((-len(data)) % 512)
archive += bytes(1024)
layer = bytes(archive)
config = jcs_fixture({
    "id": "openagcp://tenant/example/skill/hello",
    "version": "1.0.0", "profile": "OCSAP-1",
    "files": [{"path": p, "digest": sha(d), "executable": False}
              for p,d in sorted(files.items())],
    "requires": {"tools": [], "capabilities": []},
    "governance": {"classification": "public"},
    "scripts": []
})
def descriptor(media, blob):
    return {"mediaType": media, "size": len(blob), "digest": sha(blob)}
manifest = jcs_fixture({
    "schemaVersion": 2,
    "mediaType": "application/vnd.oci.image.manifest.v1+json",
    "artifactType": "application/vnd.openagcp.skill.v1",
    "config": descriptor("application/vnd.openagcp.skill.config.v1+json", config),
    "layers": [descriptor("application/vnd.openagcp.skill.v1.tar", layer)]
})
for name, blob in [("file", files["SKILL.md"]), ("layer", layer),
                   ("config", config), ("manifest", manifest)]:
    print(name, len(blob), sha(blob))
