"""
Incremental backup with SHA-256 manifests (R3 P-1; MASTER section 2: backup
location R1/90_备份/, after each experiment and every 1,000 calls).

backup_tree(src, dest_root, label):
  - copies every file under `src` whose size/mtime differs from the copy
    already in dest_root/<basename(src)>/ (incremental);
  - writes dest_root/SHA256SUMS_<label>.txt covering ALL files of that tree
    in the backup, then re-reads the backup copies and verifies every hash
    against the source; returns a dict with counts and the verification
    result.
"""
from __future__ import annotations

import hashlib
import os
import shutil
from datetime import datetime, timezone


def sha256_file(path: str, chunk: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(chunk), b""):
            h.update(b)
    return h.hexdigest()


def backup_tree(src: str, dest_root: str, label: str) -> dict:
    src = os.path.abspath(src)
    base = os.path.basename(src.rstrip(os.sep))
    dest = os.path.join(dest_root, base)
    copied = 0
    files = []
    for root, _dirs, names in os.walk(src):
        for n in sorted(names):
            s = os.path.join(root, n)
            rel = os.path.relpath(s, src)
            d = os.path.join(dest, rel)
            files.append((s, d, rel))
            st = os.stat(s)
            if os.path.exists(d):
                dt = os.stat(d)
                if dt.st_size == st.st_size and int(dt.st_mtime) == int(st.st_mtime):
                    continue
            os.makedirs(os.path.dirname(d), exist_ok=True)
            shutil.copy2(s, d)
            copied += 1
    lines, mismatches = [], []
    for s, d, rel in files:
        hs, hd = sha256_file(s), sha256_file(d)
        lines.append(f"{hd}  {base}/{rel}")
        if hs != hd:
            mismatches.append(rel)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    manifest = os.path.join(dest_root, f"SHA256SUMS_{base}_{label}_{ts}.txt")
    os.makedirs(dest_root, exist_ok=True)
    with open(manifest, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return {"src": src, "dest": dest, "files": len(files), "copied": copied,
            "manifest": manifest, "verified": not mismatches, "mismatches": mismatches}
