# -*- coding: utf-8 -*-
"""Generate clean, path-driven endpoint methods for toleg.client.TolegClient."""
import ast, json, re, os, sys

# Emits the endpoint methods spliced into src/toleg/client.py after the
# "generated endpoint methods" marker. Run: python scripts/gen_client.py
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "data", "endpoint_map.json")
OUT = os.path.join(HERE, "_methods_generated.py")

eps = json.load(open(MAP, encoding="utf-8"))

POST_SEGS = {"make-payment","submit","create","add","edit","delete","reorder","verify",
             "top-up","device","register","feedback","balances","cancel-payment",
             "partner-applications","tut"}

def parse_path(path):
    raw = path.replace('\\?', '?')
    trailing = raw.rstrip('?').endswith('/')
    if '?' in raw:
        base, q = raw.split('?', 1)
    else:
        base, q = raw, ''
    params, fixed = [], {}
    for part in [p for p in q.split('&') if p]:
        if '=' in part:
            k, v = part.split('=', 1)
            (params.append(k) if v == '' else fixed.setdefault(k, v))
        else:
            params.append(part)
    base = base.rstrip('/')
    return base, params, fixed, trailing

def name_from_path(base, version):
    # segments after /api/vN or /qrpay/v1
    segs = base.strip('/').split('/')
    # drop 'api','vN' ; keep the rest. qrpay -> qr prefix
    if segs[0] == 'api':
        rest = segs[2:]
        name = "_".join(rest)
    elif segs[0] == 'qrpay':
        rest = segs[2:]
        name = "qr_" + "_".join(rest)
    else:
        name = "_".join(segs)
    return re.sub(r'[^a-z0-9]+', '_', name).strip('_')

def verb_from(base, ep_verb):
    seg = base.strip('/').split('/')[-1]
    if seg in POST_SEGS:
        return "POST"
    # keep GET for reads; trust map only if it says POST and seg unknown
    if seg in {"get-charges","tariffs","plans","balance","services","history","config",
               "recommendations","entities","feed","merchants","notifications",
               "saved-numbers","check","card-check"}:
        return "GET"
    return ep_verb

# collect, resolve name collisions by version suffix
prepared = []
used = {}
for ep in eps:
    base, params, fixed, trailing = parse_path(ep["path"])
    segs = base.strip('/').split('/')
    version = segs[1] if len(segs) > 1 and re.match(r'v\d+', segs[1]) else ''
    name = name_from_path(base, version)
    verb = verb_from(base, ep["verb"])
    prepared.append(dict(ep=ep, base=base, params=params, fixed=fixed, trailing=trailing,
                         name=name, verb=verb, version=version))

# find duplicate names -> suffix with version
from collections import Counter
cnt = Counter(p["name"] for p in prepared)
seen = set()
for p in prepared:
    if cnt[p["name"]] > 1:
        p["name"] = f'{p["name"]}_{p["version"]}'
    # final uniqueness guard
    n = p["name"]; i = 2
    while n in seen:
        n = f'{p["name"]}_{i}'; i += 1
    p["name"] = n; seen.add(n)

def pyp(s): return s.replace('-', '_')

lines = []
for p in sorted(prepared, key=lambda x: x["ep"]["path"]):
    ep, base, params, fixed = p["ep"], p["base"], p["params"], p["fixed"]
    name, verb, trailing = p["name"], p["verb"], p["trailing"]
    resp = ep.get("response")
    transport = ep["transport"]
    path_disp = ep["path"].replace('\\?', '?')

    # build path expression (with fixed query merged into params dict)
    args = ["self"]
    if trailing: args.append("id: str")
    for pr in params: args.append(f"{pyp(pr)}: str")
    if transport == "proto" and verb == "POST":
        args.append('req=None'); args.append('**fields')

    q_items = [f'"{k}": "{v}"' for k, v in fixed.items()] + [f'"{pr}": {pyp(pr)}' for pr in params]
    q = "{" + ", ".join(q_items) + "}" if q_items else "None"
    path_expr = f'"{base}/" + str(id)' if trailing else f'"{base}"'

    optional = ep.get("optional_query", {})
    if optional:
        assert not fixed and not trailing
        if "account" not in optional:
            args.append("*")
        args.extend(f"{key}: {kind} | None = None" for key, kind in optional.items())
        q = "_query(" + ", ".join(f"{key}={key}" for key in [*params, *optional]) + ")"
    argstr = ", ".join(args)
    if transport == "proto":
        if verb == "POST":
            reqcls = resp or "None"
            lines += [f"    async def {name}({argstr}):",
                      f'        """POST {path_disp}  ->  {resp or "?"}"""']
            if name == "register":
                lines += ["        if req is None:", '            fields.setdefault("AppVersion", self.app_version)']
            if resp:
                lines += [f"        msg = _build(pb.{reqcls}, req, fields)",
                          f'        return await self._post_proto({path_expr}, msg, pb.{resp})']
            else:
                lines += [f'        return await self._post_proto({path_expr}, _asmsg(req), None)']
            lines += [""]
        else:
            lines += [f"    async def {name}({argstr}):",
                      f'        """GET {path_disp}  ->  {resp or "?"}"""']
            rc = f"pb.{resp}" if resp else "None"
            lines += [f"        return await self._get_proto({path_expr}, {q}, {rc})", ""]
    else:  # json
        if verb == "POST":
            lines += [f"    async def {name}(self, body: dict | None = None) -> dict:",
                      f'        """POST {path_disp}  (JSON)"""',
                      f'        return await self._post_json({path_expr}, body or {{}})', ""]
        else:
            a = args
            lines += [f"    async def {name}({', '.join(a)}) -> dict:",
                      f'        """GET {path_disp}  (JSON)"""',
                      f"        return await self._get_json({path_expr}, {q})", ""]

generated = "\n".join(lines)
if "--check" in sys.argv:
    def methods(source):
        result = {}
        for node in ast.walk(ast.parse(source)):
            if isinstance(node, ast.AsyncFunctionDef):
                if ast.get_docstring(node) is not None:
                    node.body.pop(0)
                result[node.name] = ast.dump(node)
        return result

    with open(os.path.join(HERE, "../src/toleg/client.py"), encoding="utf-8") as f:
        current = methods(f.read())
    expected = methods("class Generated:\n" + generated)
    drift = sorted(k for k, v in expected.items() if current.get(k) != v)
    if drift:
        sys.exit("Out of sync: " + ", ".join(drift))
    sys.exit(0)
with open(OUT, "w", encoding="utf-8") as f:
    f.write(generated)
print(f"methods: {len(seen)}")
for p in sorted(prepared, key=lambda x:x['ep']['path']):
    print(f"  {p['verb']:<5} {p['name']:<28} {p['ep']['path']}")
