"""Build every SVG asset into ../assets and regenerate ../README.md.
Usage:  python build.py [name ...]   (names: component modules, project keys, or "projects")"""
import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
OUT = ROOT.parent / "assets"

# fixed components: module -> output file (None: the module returns {file: svg})
COMPONENTS = {
    "hero": "hero.svg",
    "intro": "identity.svg",
    "sections": None,
    "research": "research.svg",
    "stack": "stack.svg",
    "telemetry_cards": None,
    "contact": None,
    "footer": "footer.svg",
}


def project_targets():
    """Featured projects use their own component; additional ones the shared card."""
    from content import project_list
    from readme import asset
    out = {}
    for key, p in project_list():
        out["project:" + key] = (p["component"] if p["tier"] == "featured" else None, asset(p), key)
    return out


def write(fname, svg):
    dest = (ROOT.parent / fname) if "/" in fname else OUT / fname
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(svg, encoding="utf-8")
    print(f"{fname:38s} {len(svg.encode())/1024:6.1f} KB")


def main(names):
    OUT.mkdir(exist_ok=True)
    for name, fn in COMPONENTS.items():
        if names and name not in names:
            continue
        res = importlib.import_module(f"components.{name}").build()
        for fname, svg in (res if isinstance(res, dict) else {fn: res}).items():
            write(fname, svg)
    targets = project_targets()
    for tid, (mod, fname, key) in targets.items():
        if names and key not in names and "projects" not in names:
            continue
        if mod:
            svg = importlib.import_module(f"components.{mod}").build()
        else:
            svg = importlib.import_module("components.project_card").build_card(key)
        write(fname, svg)
    # drop artwork of projects that were hidden or removed from the registry
    keep = {fname for _, fname, _ in targets.values()}
    for old in OUT.glob("project-*.svg"):
        if old.name not in keep:
            old.unlink()
            print(f"removed stale {old.name}")
    import readme
    (ROOT.parent / "README.md").write_text(readme.build(), encoding="utf-8")
    print("README.md regenerated")


if __name__ == "__main__":
    main(sys.argv[1:])
