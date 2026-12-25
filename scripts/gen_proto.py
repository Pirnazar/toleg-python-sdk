# -*- coding: utf-8 -*-
"""Generate src/toleg/_proto/toleg.proto from scripts/data/proto_schema.json.

Run from the package root:  python scripts/gen_proto.py
Then regenerate the Python bindings:
  python -m grpc_tools.protoc -Isrc/toleg/_proto --python_out=src/toleg/_proto --pyi_out=src/toleg/_proto \
      src/toleg/_proto/toleg.proto
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
JSON = os.path.join(HERE, "data", "proto_schema.json")
OUTDIR = os.path.join(ROOT, "src", "toleg", "_proto")
os.makedirs(OUTDIR, exist_ok=True)
OUT = os.path.join(OUTDIR, "toleg.proto")

schema = json.load(open(JSON, encoding="utf-8"))
SCALARS = {"string", "int64", "int32", "double", "float", "bool", "bytes", "uint32", "uint64"}


def proto_type(field):
    t = field["type"]
    if t.startswith("repeated "):
        return "repeated " + t[len("repeated "):]
    if t.startswith("map<"):
        k, v = [x.strip() for x in t[4:-1].split(",", 1)]
        low = lambda s: s.lower() if s.lower() in SCALARS else s
        return f"map<{low(k)}, {low(v)}>"
    return t


by_file = {}
for msg, info in schema.items():
    by_file.setdefault(info["file"], []).append((msg, info["fields"]))

lines = ['syntax = "proto3";', '', 'package toleg;', '',
         '// Reconstructed from TMCELL Toleg 2.15.7 libapp.so (Blutter).',
         '// Known BuilderInfo fields. Unknown fields are preserved by protobuf.', '']
for fname in sorted(by_file):
    lines.append(f'// ===== {fname} =====')
    for msg, fields in sorted(by_file[fname]):
        lines.append(f'message {msg} {{')
        for fl in fields:
            lines.append(f'  {proto_type(fl)} {fl["name"]} = {fl["tag"]};')
        lines.append('}')
        lines.append('')

open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("wrote", OUT, "| messages:", len(schema))
