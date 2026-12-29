"""Step 1: download the raw archives and record exactly what we got.

Each archive is unpacked into its own folder. data/manifest.csv is committed,
the archives are not. If a file's checksum ever differs from the manifest, the
upstream data changed and the run stops.
"""
import csv
import hashlib
import tarfile
import urllib.request
from datetime import date

from .config import BASE_URL, DATASETS, MANIFEST, RAW, SEASONS, file_stem

FIELDS = ["file", "url", "bytes", "sha256", "downloaded"]


def read_manifest() -> dict:
    if not MANIFEST.exists():
        return {}
    with MANIFEST.open() as f:
        return {r["file"]: r for r in csv.DictReader(f)}


def main() -> None:
    manifest = read_manifest()
    RAW.mkdir(parents=True, exist_ok=True)
    for season in SEASONS:
        for dataset in DATASETS:
            for playoffs in (False, True):
                stem = file_stem(dataset, season, playoffs)
                archive = RAW / f"{stem}.tar.xz"
                url = f"{BASE_URL}/{archive.name}"
                if not archive.exists():
                    with urllib.request.urlopen(url, timeout=120) as r:
                        archive.write_bytes(r.read())
                digest = hashlib.sha256(archive.read_bytes()).hexdigest()
                known = manifest.get(archive.name)
                if known and known["sha256"] != digest:
                    raise SystemExit(f"{archive.name} differs from the manifest: upstream data changed")
                if not known:
                    manifest[archive.name] = dict(
                        file=archive.name, url=url, bytes=archive.stat().st_size,
                        sha256=digest, downloaded=date.today().isoformat())
                folder = RAW / stem
                if not folder.exists():
                    with tarfile.open(archive) as t:
                        t.extractall(folder, filter="data")
        print(f"{season}: ok", flush=True)
    with MANIFEST.open("w", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(manifest[k] for k in sorted(manifest))
    print(f"{len(manifest)} files, {sum(int(r['bytes']) for r in manifest.values()) / 1e6:.0f} MB")


if __name__ == "__main__":
    main()
