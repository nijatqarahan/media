#!/usr/bin/env python3
"""Re-pack the prebuilt APK shell with the current web app, icons and manifest tweaks.

No Android SDK is needed for this step (zipalign + apksigner run afterwards in the workflow).

  python3 tools/repack.py --base base/app-base.apk --web web --icons icons --out build/unsigned.apk --version-code 101
"""
import argparse, os, struct, sys, zipfile

ICON_MAP = {                       # file in ./icons  ->  path inside the APK
    "ic_launcher_art.png": "res/drawable/ic_launcher_art.png",   # adaptive icon art (432x432)
    "ic_launcher.png": "res/mipmap-xxxhdpi-v4/ic_launcher.png",  # legacy icon (192x192)
}


def _pool(d):
    u16 = lambda o: struct.unpack_from("<H", d, o)[0]
    u32 = lambda o: struct.unpack_from("<I", d, o)[0]
    pos, out = 8, []
    while pos < len(d):
        t, sz = u16(pos), u32(pos + 4)
        if t == 1:
            n, fl, so = u32(pos + 8), u32(pos + 16), u32(pos + 20)
            for i in range(n):
                p = pos + so + u32(pos + 28 + 4 * i)
                if fl & 0x100:
                    l = d[p]; p += 1
                    if l & 0x80: p += 1
                    l2 = d[p]; p += 1
                    if l2 & 0x80:
                        l2 = ((l2 & 0x7F) << 8) | d[p]; p += 1
                    out.append(bytes(d[p:p + l2]).decode("utf8", "replace"))
                else:
                    l = u16(p); out.append(bytes(d[p + 2:p + 2 + l * 2]).decode("utf16"))
            return out
        pos += sz
    return out


def patch_manifest(data, version_code=None, debuggable=False):
    """Edit attributes of the binary AndroidManifest.xml in place (sizes never change)."""
    d = bytearray(data)
    u16 = lambda o: struct.unpack_from("<H", d, o)[0]
    u32 = lambda o: struct.unpack_from("<I", d, o)[0]
    strings = _pool(bytes(d))
    pos, done = 8, []
    while pos < len(d):
        t, sz = u16(pos), u32(pos + 4)
        if t == 0x102:                               # XML_START_ELEMENT
            name = strings[u32(pos + 20)]
            cnt, astart = u16(pos + 28), u16(pos + 24)
            for i in range(cnt):
                a = pos + 16 + astart + i * 20
                an = strings[u32(a + 4)]
                if name == "application" and an == "debuggable":
                    struct.pack_into("<I", d, a + 16, 0xFFFFFFFF if debuggable else 0); done.append("debuggable=%s" % debuggable)
                if name == "manifest" and an == "versionCode" and version_code:
                    struct.pack_into("<I", d, a + 16, int(version_code)); done.append("versionCode=%s" % version_code)
        pos += sz
    return bytes(d), done


def collect_web(web):
    files = {}
    for root, _, fs in os.walk(web):
        for f in fs:
            p = os.path.join(root, f)
            rel = os.path.relpath(p, web).replace(os.sep, "/")
            if f.endswith(".zip"):                      # fonts/uy.zip -> assets/fonts/uy/...
                base = os.path.dirname(rel)
                with zipfile.ZipFile(p) as z:
                    for n in z.namelist():
                        if not n.endswith("/"):
                            files["assets/" + (base + "/" if base else "") + n] = z.read(n)
            else:
                files["assets/" + rel] = open(p, "rb").read()
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True); ap.add_argument("--web", required=True)
    ap.add_argument("--icons", default=None); ap.add_argument("--out", required=True)
    ap.add_argument("--version-code", type=int, default=None)
    ap.add_argument("--keep-debuggable", action="store_true")
    a = ap.parse_args()

    web = collect_web(a.web)
    if "assets/index.html" not in web:
        sys.exit("web/index.html is missing")
    icons = {}
    if a.icons:
        for src, dst in ICON_MAP.items():
            p = os.path.join(a.icons, src)
            if os.path.exists(p): icons[dst] = open(p, "rb").read()

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    base = zipfile.ZipFile(a.base)
    with zipfile.ZipFile(a.out, "w") as out:
        for info in base.infolist():
            n = info.filename
            if n.startswith("assets/"): continue                                  # replaced by ./web
            if n.startswith("META-INF/") and n.upper().endswith((".SF", ".RSA", ".DSA", ".EC", ".MF")): continue
            data = base.read(n)
            if n == "AndroidManifest.xml":
                data, done = patch_manifest(data, a.version_code, debuggable=a.keep_debuggable); print("manifest:", ", ".join(done) or "unchanged")
            if n in icons: data = icons[n]; print("icon replaced:", n)
            zi = zipfile.ZipInfo(n, date_time=(2026, 1, 1, 0, 0, 0))
            zi.compress_type = info.compress_type; zi.external_attr = info.external_attr
            out.writestr(zi, data)
        for n, data in sorted(web.items()):
            zi = zipfile.ZipInfo(n, date_time=(2026, 1, 1, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            out.writestr(zi, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    print("web files:", len(web), "| output: %s (%.1f MB)" % (a.out, os.path.getsize(a.out) / 1e6))


if __name__ == "__main__":
    main()
