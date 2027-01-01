#!/usr/bin/env python3
"""Build Facebook Open Graph image (1200x630 JPG), docs/assets/, and docs/data.json.

Built by Rick Jefferson | RJ Business Solutions (https://rickjefferson.com)
"Empowering Generational Wealth" — "Knowledge creates options. Systems create freedom."
"""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

KB_ROOT = Path(__file__).resolve().parent.parent
DOCS_DIR = KB_ROOT / "docs"
DOCS_ASSETS = DOCS_DIR / "assets"
ROOT_ASSETS = KB_ROOT / "assets"

sys.path.insert(0, str(KB_ROOT))
import brain_engine as be  # noqa: E402

NAVY_DARK = (4, 11, 22)
NAVY = (7, 20, 38)
NAVY_CARD = (11, 29, 54)
GOLD = (197, 160, 89)
GOLD_LIGHT = (242, 223, 179)
CYAN = (79, 209, 224)
CYAN_LIGHT = (165, 243, 252)
WHITE = (245, 241, 232)
SLATE = (203, 213, 225)
MUTED = (148, 163, 184)


def _load_font(candidates: list[str], size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    font_dirs = [
        Path(r"C:\Windows\Fonts"),
        Path("/usr/share/fonts/truetype/dejavu"),
        Path("/usr/share/fonts/truetype/liberation"),
        Path("/System/Library/Fonts"),
    ]
    for name in candidates:
        for d in font_dirs:
            path = d / name
            if path.is_file():
                try:
                    return ImageFont.truetype(str(path), size=size)
                except OSError:
                    continue
    return ImageFont.load_default()


def build_og_image(out_path: Path) -> dict:
    w, h = 1200, 630
    img = Image.new("RGB", (w, h), NAVY)
    draw = ImageDraw.Draw(img)

    # Smooth diagonal-vertical gradient
    for y in range(h):
        t = y / float(h - 1)
        r = int(NAVY_DARK[0] + (NAVY[0] - NAVY_DARK[0]) * (1 - abs(t - 0.5) * 1.4))
        g = int(NAVY_DARK[1] + (NAVY[1] - NAVY_DARK[1]) * (1 - abs(t - 0.5) * 1.4))
        b = int(NAVY_DARK[2] + (NAVY[2] - NAVY_DARK[2]) * (1 - abs(t - 0.5) * 1.4))
        draw.line([(0, y), (w, y)], fill=(max(0, r), max(0, g), max(0, b)))

    # Subtle cyan grid
    grid_color = (14, 42, 68)
    for gx in range(40, w, 48):
        draw.line([(gx, 0), (gx, h)], fill=grid_color, width=1)
    for gy in range(40, h, 48):
        draw.line([(0, gy), (w, gy)], fill=grid_color, width=1)

    # Outer double border (Gold + subtle inner Cyan line)
    draw.rounded_rectangle([(18, 18), (w - 18, h - 18)], radius=20, outline=GOLD, width=3)
    draw.rounded_rectangle([(30, 30), (w - 30, h - 30)], radius=14, outline=(52, 118, 136), width=1)

    # Corner diamond accents
    for cx, cy, col in [
        (52, 52, GOLD),
        (w - 52, 52, GOLD),
        (52, h - 52, CYAN),
        (w - 52, h - 52, CYAN),
    ]:
        draw.polygon([(cx, cy - 8), (cx + 8, cy), (cx, cy + 8), (cx - 8, cy)], fill=col)

    # Fonts
    f_eyebrow = _load_font(["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"], 18)
    f_title = _load_font(["georgiab.ttf", "timesbd.ttf", "DejaVuSerif-Bold.ttf"], 52)
    f_title2 = _load_font(["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"], 32)
    f_sub = _load_font(["segoeui.ttf", "arial.ttf", "DejaVuSans.ttf"], 23)
    f_pill = _load_font(["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"], 19)
    f_quote = _load_font(["georgiai.ttf", "timesi.ttf", "DejaVuSerif-Italic.ttf"], 21)
    f_foot = _load_font(["segoeuib.ttf", "arialbd.ttf", "DejaVuSans-Bold.ttf"], 16)

    # Embed RJ Business Solutions logo badge (top-right)
    logo_src = ROOT_ASSETS / "rj_business_solutions_logo.jpg"
    if logo_src.is_file():
        logo = Image.open(logo_src).convert("RGB")
        badge_size = 132
        logo.thumbnail((badge_size, badge_size), Image.Resampling.LANCZOS)
        lw, lh = logo.size
        bx = w - 82 - lw
        by = 68
        draw.rounded_rectangle(
            [(bx - 8, by - 8), (bx + lw + 8, by + lh + 8)],
            radius=16,
            fill=NAVY_CARD,
            outline=GOLD,
            width=3,
        )
        img.paste(logo, (bx, by))

    # Eyebrow
    draw.text((82, 74), "RJ BUSINESS SOLUTIONS  •  ARCHITECTED BY RICK JEFFERSON", font=f_eyebrow, fill=CYAN)

    # Top divider line
    draw.line([(82, 114), (w - 250, 114)], fill=GOLD, width=2)

    # Headline
    draw.text((82, 140), "BLOOD KNOWLEDGE BASE", font=f_title, fill=GOLD_LIGHT)
    draw.text((82, 218), "& LANG BRAIN OS  •  v0.0.25 VERIFIED", font=f_title2, fill=WHITE)

    # Subheadline
    draw.text(
        (82, 282),
        "Free Open-Source Vault  ·  8-Tool FastMCP  ·  93 Error Codes  ·  116 Packages",
        font=f_sub,
        fill=SLATE,
    )
    draw.text(
        (82, 318),
        "15 Verified CS Papers  ·  6-Week Mastery Roadmap  ·  Live Playground",
        font=f_sub,
        fill=SLATE,
    )

    # 3 Funnel Pills: USE IT / RATE IT / COLLAB
    pills = [
        ("1. USE IT FREE", NAVY_CARD, GOLD, GOLD_LIGHT),
        ("2. STAR & RATE IT", NAVY_CARD, CYAN, CYAN_LIGHT),
        ("3. COLLAB & GET FEATURED", GOLD, GOLD_LIGHT, NAVY_DARK),
    ]
    px = 82
    py = 398
    for label, bg_col, border_col, txt_col in pills:
        bbox = draw.textbbox((0, 0), label, font=f_pill)
        tw = bbox[2] - bbox[0]
        pw = tw + 46
        ph = 56
        draw.rounded_rectangle([(px, py), (px + pw, py + ph)], radius=12, fill=bg_col, outline=border_col, width=2)
        draw.text((px + 23, py + 16), label, font=f_pill, fill=txt_col)
        px += pw + 22

    # Bottom divider & quote bar
    draw.line([(82, 504), (w - 82, 504)], fill=(52, 118, 136), width=2)
    draw.text(
        (82, 528),
        "“Knowledge creates options. Systems create freedom.”",
        font=f_quote,
        fill=GOLD,
    )
    right_txt = "RICKJEFFERSON.COM  •  MIT OPEN SOURCE"
    rb = draw.textbbox((0, 0), right_txt, font=f_foot)
    draw.text((w - 82 - (rb[2] - rb[0]), 531), right_txt, font=f_foot, fill=MUTED)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(str(out_path), format="JPEG", quality=92, optimize=True)
    size_kb = round(out_path.stat().st_size / 1024, 1)
    return {"path": str(out_path.relative_to(KB_ROOT)), "width": w, "height": h, "size_kb": size_kb}


def copy_docs_assets() -> list[str]:
    DOCS_ASSETS.mkdir(parents=True, exist_ok=True)
    copied: list[str] = []
    for fname in ("rj_business_solutions_logo.jpg", "rj_logo.svg"):
        src = ROOT_ASSETS / fname
        if src.is_file():
            dst = DOCS_ASSETS / fname
            shutil.copy2(src, dst)
            copied.append(str(dst.relative_to(KB_ROOT)))
    return copied


def export_data_json(out_path: Path) -> dict:
    be._ensure_built()
    with (KB_ROOT / "catalog.json").open("r", encoding="utf-8") as fh:
        catalog = json.load(fh)

    with be.get_conn() as conn:
        error_codes = [
            dict(r)
            for r in conn.execute("SELECT code, raised_when, fix FROM error_codes ORDER BY code").fetchall()
        ]
        packages = [
            dict(r)
            for r in conn.execute(
                "SELECT name, category, purpose, authority, is_early, is_unaudited "
                "FROM packages ORDER BY category, name"
            ).fetchall()
        ]
        papers = [
            dict(r)
            for r in conn.execute(
                "SELECT id, pillar, authors, year, title, venue, doi FROM papers ORDER BY id"
            ).fetchall()
        ]
        modules = [
            dict(r)
            for r in conn.execute(
                "SELECT module_num, week, title FROM mastery_modules ORDER BY module_num"
            ).fetchall()
        ]

    repo_url = "https://github.com/rjbizsolution23-wq/blood-knowledge-base"
    pages_url = "https://rjbizsolution23-wq.github.io/blood-knowledge-base/"

    payload = {
        "schema_version": 1,
        "version": catalog.get("syntax_snapshot", "v0.0.25"),
        "repo": {
            "owner": "rjbizsolution23-wq",
            "name": "blood-knowledge-base",
            "url": repo_url,
            "pages_url": pages_url,
            "issues_url": f"{repo_url}/issues",
            "discussions_url": f"{repo_url}/discussions",
            "submit_url": f"{repo_url}/issues/new?template=submit_resource.yml",
            "good_first_issue_url": f"{repo_url}/labels/good%20first%20issue",
        },
        "branding": catalog.get("branding", {}),
        "counts": {
            "error_codes": len(error_codes),
            "packages": len(packages),
            "papers": len(papers),
            "mastery_modules": len(modules),
        },
        "error_codes": error_codes,
        "packages": packages,
        "papers": papers,
        "mastery_modules": modules,
    }
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return {"path": str(out_path.relative_to(KB_ROOT)), "counts": payload["counts"]}


def main() -> int:
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    og_info = build_og_image(DOCS_DIR / "og-blood-facebook.jpg")
    copied = copy_docs_assets()
    data_info = export_data_json(DOCS_DIR / "data.json")
    print(json.dumps({"og_image": og_info, "copied_assets": copied, "data_json": data_info}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
