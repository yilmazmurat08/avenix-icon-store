#!/usr/bin/env python3
"""Builds the files of the Icon Universe online store from pack folders.

    python3 tools/iconuniverse/publish.py OUT_DIR PACK_DIR [PACK_DIR ...]

Each PACK_DIR holds manifest.json, cover.webp and the icon files (the same layout as
app/src/main/assets/icons/<id>). OUT_DIR receives:

    catalog.json                 the list the app reads (links are relative to it)
    packs/<id>-v<version>.zip    one zip per pack, files at the zip root
    covers/<id>-v<version>.webp  the store picture

Upload OUT_DIR as it is to any static HTTPS host and give the app the address of
catalog.json. To add a pack later, run this again with the new folder: no app update.
"""
import hashlib, json, os, shutil, sys, zipfile

def pack_zip(src, dest):
    names = sorted(os.listdir(src))
    with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED) as z:
        for n in names:
            p = os.path.join(src, n)
            # store.json only carries store text (description, tags, palette): it is not part of the pack.
            if os.path.isfile(p) and n != "store.json":
                # Fixed timestamps keep the checksum the same for unchanged packs.
                info = zipfile.ZipInfo(n, date_time=(2026, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                with open(p, "rb") as f:
                    z.writestr(info, f.read())

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()

def main(out, dirs):
    os.makedirs(os.path.join(out, "packs"), exist_ok=True)
    os.makedirs(os.path.join(out, "covers"), exist_ok=True)
    cat_path = os.path.join(out, "catalog.json")
    catalog = json.load(open(cat_path)) if os.path.exists(cat_path) else {"schema": 1, "packs": []}
    by_id = {p["id"]: p for p in catalog["packs"]}
    for d in dirs:
        m = json.load(open(os.path.join(d, "manifest.json")))
        missing = [f for f in list(m["icons"].values()) + [m["cover"]] if not os.path.isfile(os.path.join(d, f))]
        if missing:
            sys.exit(f"{m['id']}: missing {missing[:5]}")
        pid, ver = m["id"], m["version"]
        zname = f"packs/{pid}-v{ver}.zip"
        pack_zip(d, os.path.join(out, zname))
        cname = f"covers/{pid}-v{ver}.webp"
        shutil.copyfile(os.path.join(d, m["cover"]), os.path.join(out, cname))
        by_id[pid] = {
            "id": pid, "name": m["name"], "collection": m.get("collection", "premium"), "tags": m.get("tags", []),
            "version": ver, "iconCount": m["iconCount"], "sizeBytes": os.path.getsize(os.path.join(out, zname)),
            "url": zname, "sha256": sha256(os.path.join(out, zname)), "cover": cname, "minAppVersion": m.get("minAppVersion", 0),
            "description": m.get("description", ""), "palette": m.get("palette", []), "addedAt": m.get("addedAt", ""),
        }
        extra = os.path.join(d, "store.json")
        if os.path.isfile(extra):
            # Store text added later without changing the pack (same zip, same checksum, no update shown).
            for k, v in json.load(open(extra)).items():
                if k in ("description", "tags", "palette", "addedAt"):
                    by_id[pid][k] = v
        print(f"{pid} v{ver}: {by_id[pid]['sizeBytes']} bytes")
    from datetime import datetime, timezone
    catalog = {"schema": 1, "updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "packs": sorted(by_id.values(), key=lambda p: p["id"])}
    with open(cat_path, "w") as f:
        json.dump(catalog, f, indent=1, ensure_ascii=False)
    print(f"catalog.json: {len(catalog['packs'])} packs")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
