#!/usr/bin/env python3
"""One-time, exact-baseline sitemap migration for MSDS Moa. Default: dry run."""
import argparse
import collections
import fcntl
import hashlib
import os
from pathlib import Path
import stat
import tempfile
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET

BASE = "https://msdsmoa.com"
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"
OLD = "9812a35e856b403c07c3e470c312774176b8d58b60197eac10d8c9779faa7e70"
COUNT = 49784
CHUNK = 20000
ET.register_namespace("", NS)

def q(tag):
    return f"{{{NS}}}{tag}"

def sha(data):
    return hashlib.sha256(data).hexdigest()

def xml(tree):
    return ET.tostring(tree, encoding="utf-8", xml_declaration=True) + b"\n"

def read_regular(p):
    if not stat.S_ISREG(p.lstat().st_mode):
        raise ValueError(f"Not a regular file: {p.name}")
    return p.read_bytes()

def entries(data):
    root = ET.fromstring(data)
    if root.tag != q("urlset") or root.attrib:
        raise ValueError("Expected a plain sitemap urlset")
    out = {}
    for row in root:
        locs = row.findall(q("loc"))
        if row.tag != q("url") or len(locs) != 1 or not locs[0].text:
            raise ValueError("Invalid sitemap entry")
        u = locs[0].text
        parsed = urlsplit(u)
        if not u.startswith(BASE + "/") or parsed.fragment or len(u) >= 2048 or u in out:
            raise ValueError(f"Invalid or duplicate URL: {u}")
        out[u] = row
    if not out:
        raise ValueError("Empty sitemap")
    return out

def build(rows):
    other, products = [], []
    for u, row in rows.items():
        (products if urlsplit(u).path.startswith("/products/") else other).append(row)
    groups = [("sitemap-pages.xml", other)]
    groups.extend((f"sitemap-products-{i//CHUNK+1:03d}.xml", products[i:i+CHUNK])
                  for i in range(0, len(products), CHUNK))
    index = ET.Element(q("sitemapindex"))
    shards, counts, combined = {}, {}, {}
    for name, group in groups:
        if not group or len(group) > 50000:
            raise ValueError("Invalid shard size")
        root = ET.Element(q("urlset"))
        root.extend(group)
        part = xml(root)
        if len(part) > 52428800:
            raise ValueError("Shard exceeds 50 MiB")
        got = entries(part)
        if combined.keys() & got.keys():
            raise ValueError("Cross-shard overlap")
        combined.update(got)
        counts[name] = len(got)
        shards[name] = part
        ET.SubElement(ET.SubElement(index, q("sitemap")), q("loc")).text = BASE + "/" + name
    # Verify URLs and all original per-URL XML fields, not merely totals.
    if rows.keys() != combined.keys() or any(xml(row) != xml(combined[u]) for u,row in rows.items()):
        raise ValueError("Sitemap record mismatch")
    return xml(index), shards, counts

def stage(root, data, mode):
    fd, name = tempfile.mkstemp(prefix=".sitemap-tmp-", dir=root)
    with os.fdopen(fd, "wb") as f:
        f.write(data)
        f.flush()
        os.fchmod(f.fileno(), mode)
        os.fsync(f.fileno())
    return Path(name)

def run(root, apply):
    current = root / "sitemap.xml"
    original = read_regular(current)
    if sha(original) != OLD:
        if sha(original) != EXPECTED_INDEX:
            raise ValueError("Unexpected sitemap baseline. No files changed.")
        for name, digest in EXPECTED_PARTS.items():
            if sha(read_regular(root/name)) != digest:
                raise ValueError(f"Existing index has a missing or changed shard: {name}")
        print(f"ALREADY APPLIED: {COUNT:,} URLs across {len(EXPECTED_PARTS)} sitemaps.")
        return
    rows = entries(original)
    if len(rows) != COUNT:
        raise ValueError("Unexpected URL count")
    index, shards, counts = build(rows)
    actual = {n: sha(b) for n,b in shards.items()}
    if EXPECTED_INDEX and (sha(index) != EXPECTED_INDEX or actual != EXPECTED_PARTS):
        raise ValueError("Generated files differ from verified release")
    existing = set()
    for n, b in shards.items():
        p = root/n
        if os.path.lexists(p):
            if read_regular(p) != b:
                raise ValueError(f"Refusing to overwrite {n}")
            existing.add(n)
        print(f"{n}: {counts[n]:,} URLs  SHA256 {actual[n]}")
    print(f"sitemap.xml: SHA256 {sha(index)}")
    if not apply:
        print(f"DRY RUN: {len(rows):,} URLs, no files changed.")
        return
    if not EXPECTED_INDEX:
        raise ValueError("Release manifest missing")
    backup = Path(tempfile.mkdtemp(prefix="msdsmoa-sitemap-backup-"))
    (backup / current.name).write_bytes(original)
    mode = stat.S_IMODE(current.stat().st_mode)
    staged = {}
    created = []
    switched = False
    try:
        for n, b in {**shards, current.name: index}.items():
            if n not in existing:
                staged[n] = stage(root, b, mode)
        for n in shards:
            if n in staged:
                os.link(staged[n], root/n)  # no clobber, even on a concurrent create
                created.append(n)
        for n,b in shards.items():
            if read_regular(root/n) != b:
                raise ValueError(f"Shard readback failed: {n}")
        if read_regular(current) != original:
            raise ValueError("Baseline changed during apply")
        os.replace(staged[current.name], current)  # children visible before index
        switched = True
        print(f"Backup: {backup / current.name}")
        print(f"APPLIED: {len(rows):,} URLs across {len(shards)} sitemaps.")
    finally:
        if not switched:
            for n in created:
                (root/n).unlink(missing_ok=True)
        for p in staged.values():
            p.unlink(missing_ok=True)

# Pinned, independently verified release outputs.
EXPECTED_INDEX = "f193e166ea98751428f2b640130c92a7d51282a72e8d6d51a7e0c20e14b3dda0"
EXPECTED_PARTS = {
    "sitemap-pages.xml": "9eb3b3892c6a54588ac8b2f664414a7cd386e2a8e48ea3bc57fad5c8d2857560",
    "sitemap-products-001.xml": "19cca00ba3e1be60b361842d77c5185e72712f88b4feb3ea9a89c6765c618962",
    "sitemap-products-002.xml": "07aa3e132a742a83c45576003c8d95bedb94bdbd883cfcb1ac946d9a44b88710",
    "sitemap-products-003.xml": "dd7efa2ed49162a96daba70f2d53816ec9b0f985c12613d77b9827057a2602e8",
}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--apply", action="store_true")
    a = p.parse_args()
    try:
        # Advisory directory lock serializes repeated invocations without creating a lock file.
        fd = os.open(a.root, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX)
            run(a.root, a.apply)
        finally:
            os.close(fd)
    except (OSError, ValueError, ET.ParseError) as e:
        p.exit(1, f"NOT APPLIED: {e}\n")

if __name__ == "__main__":
    main()
