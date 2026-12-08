#!/usr/bin/env python3
"""Register, list and describe presentation templates for the deck-template skill.

    register_template.py register <name> <file.pptx> [--pptlib helper.py] [--preview img] [--notes "..."] [--force]
    register_template.py list
    register_template.py show <name>

A registered template lives in references/templates/<name>/:
    template.pptx   the .pptx (or .potx) copied as is
    layouts.md      slide size, masters and layout names (generated; needs python-pptx, else a stub)
    style.md        hand-written conventions (fonts, colors, header/footer, geometry); created as a stub
    pptlib.py       optional helper module used by build scripts
    preview.jpg     optional thumbnail sheet
and is listed in references/registry.json.
"""
import argparse
import json
import re
import shutil
import sys
from datetime import date
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parents[1]
TEMPLATES = SKILL_DIR / "references" / "templates"
REGISTRY = SKILL_DIR / "references" / "registry.json"
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}$")

STYLE_STUB = """# {name} 양식 메모

> `register_template.py`가 만든 초안이다. 템플릿을 열어 보고 아래를 채운다.

## 쓰는 레이아웃
- 표지: `new_slide(prs, <master>, "<layout>")`
- 본문: `new_slide(prs, <master>, "<layout>")`

## 글꼴·색
- 제목 글꼴 / 본문 글꼴:
- 주 색상(HEX):

## 머리글·바닥글 규칙
- 머리글: 섹션 번호 + 제목 + 부제 위치
- 바닥글: 출처 표기 위치(y)

## 본문 영역(인치)
- 가로 범위 X0~X1, 세로 시작 Y0, 하단 한계:

## 피해야 할 것
- 
"""


def load_registry() -> dict:
    if REGISTRY.exists():
        return json.loads(REGISTRY.read_text(encoding="utf-8"))
    return {"templates": {}}


def save_registry(reg: dict) -> None:
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    REGISTRY.write_text(json.dumps(reg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def describe_layouts(pptx_path: Path) -> str:
    """Markdown listing of slide size, masters, layouts and placeholders. Stub without python-pptx."""
    try:
        from pptx import Presentation
    except ImportError:
        return (
            "# layouts\n\npython-pptx가 없어 레이아웃을 읽지 못했다. "
            "`uv run --with python-pptx --with lxml python scripts/register_template.py show <name>` "
            "또는 `pip install python-pptx` 후 다시 등록하면 채워진다.\n"
        )
    prs = Presentation(str(pptx_path))
    w, h = prs.slide_width / 914400, prs.slide_height / 914400
    lines = [f"# layouts of {pptx_path.name}", "", f"- slide size: {w:.3f} x {h:.3f} in", f"- sample slides in file: {len(prs.slides)}", ""]
    for mi, m in enumerate(prs.slide_masters):
        lines.append(f"## master {mi} ({len(m.slide_layouts)} layouts)")
        lines.append("")
        lines.append("| layout name | placeholders |")
        lines.append("|---|---|")
        for lay in m.slide_layouts:
            phs = []
            for ph in lay.placeholders:
                t = str(ph.placeholder_format.type).split(".")[-1].split(" ")[0]
                phs.append(t)
            lines.append(f"| `{lay.name}` | {', '.join(phs) if phs else '(none)'} |")
        lines.append("")
    if len(prs.slides):
        lines.append("## sample slides")
        lines.append("")
        for i, s in enumerate(prs.slides, 1):
            lines.append(f"- slide {i}: layout `{s.slide_layout.name}`")
        lines.append("")
    return "\n".join(lines)


def cmd_register(a: argparse.Namespace) -> int:
    if not NAME_RE.match(a.name):
        print(f"error: name must match {NAME_RE.pattern} (got {a.name!r})", file=sys.stderr)
        return 2
    src = Path(a.pptx).expanduser().resolve()
    if not src.is_file() or src.suffix.lower() not in (".pptx", ".potx"):
        print(f"error: not a .pptx/.potx file: {src}", file=sys.stderr)
        return 2
    dest = TEMPLATES / a.name
    if dest.exists() and not a.force:
        print(f"error: template '{a.name}' exists at {dest}; use --force to replace", file=sys.stderr)
        return 1
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / f"template{src.suffix.lower()}"
    if src != target.resolve():  # registering a file already in place is allowed
        shutil.copy2(src, target)
    (dest / "layouts.md").write_text(describe_layouts(dest / f"template{src.suffix.lower()}"), encoding="utf-8")
    if not (dest / "style.md").exists() or a.force and a.reset_style:
        (dest / "style.md").write_text(STYLE_STUB.format(name=a.name), encoding="utf-8")
    if a.pptlib:
        shutil.copy2(Path(a.pptlib).expanduser(), dest / "pptlib.py")
    if a.preview:
        p = Path(a.preview).expanduser()
        shutil.copy2(p, dest / f"preview{p.suffix.lower()}")
    reg = load_registry()
    reg["templates"][a.name] = {
        "file": f"templates/{a.name}/template{src.suffix.lower()}",
        "source": str(src),
        "registered": date.today().isoformat(),
        "notes": a.notes or reg["templates"].get(a.name, {}).get("notes", ""),
        "pptlib": bool(a.pptlib) or (dest / "pptlib.py").exists(),
    }
    save_registry(reg)
    print(f"registered '{a.name}' -> {dest}")
    return 0


def cmd_list(_: argparse.Namespace) -> int:
    reg = load_registry()
    if not reg["templates"]:
        print("(no templates registered)")
        return 0
    for name, meta in sorted(reg["templates"].items()):
        print(f"{name:16s} {meta['file']:40s} {meta.get('registered','')}  {meta.get('notes','')}")
    return 0


def cmd_show(a: argparse.Namespace) -> int:
    reg = load_registry()
    meta = reg["templates"].get(a.name)
    if not meta:
        print(f"error: unknown template '{a.name}'", file=sys.stderr)
        return 1
    d = TEMPLATES / a.name
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    for f in ("style.md", "layouts.md"):
        p = d / f
        if p.exists():
            print(f"\n--- {p}\n")
            print(p.read_text(encoding="utf-8"))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("register", help="copy a .pptx into the skill and list it in the registry")
    r.add_argument("name", help="short id, e.g. yonsei (lowercase, digits, hyphen)")
    r.add_argument("pptx", help="template .pptx/.potx to copy")
    r.add_argument("--pptlib", help="helper .py module to copy next to the template")
    r.add_argument("--preview", help="thumbnail image to copy as preview.<ext>")
    r.add_argument("--notes", help="one-line description stored in the registry")
    r.add_argument("--force", action="store_true", help="replace an existing template")
    r.add_argument("--reset-style", action="store_true", help="with --force: also overwrite style.md with the stub")
    r.set_defaults(fn=cmd_register)
    l = sub.add_parser("list", help="list registered templates")
    l.set_defaults(fn=cmd_list)
    s = sub.add_parser("show", help="print registry entry, style.md and layouts.md")
    s.add_argument("name")
    s.set_defaults(fn=cmd_show)
    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
