#!/usr/bin/env python3
"""Social preview cards (1200x630), one per site language: assets/og-en.jpg, assets/og-zh.jpg.

Rule (Fabio, 15/12/2026): every site's preview must be evocative and in the sharer's language.
Texts and figures come from the built pages (index.html, zh/index.html) and site/content.<lang>.json, so the
cards follow the site. Run after tools/build_site.py:  python3 tools/og/og_cards.py   (needs google-chrome, convert)
"""
import base64, html, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
e = html.escape


def card(lang: str) -> str:
    c = json.loads((ROOT / f"site/content.{lang}.json").read_text("utf-8"))
    page = (ROOT / ("index.html" if lang == "en" else f"{lang}/index.html")).read_text("utf-8")
    stats = re.findall(r'<div class="stat"><b data-n="(\d+)">\d+</b><span>([^<]+)</span>', page)[:4]
    ident, hero = c["identity"], c["hero"]
    face = base64.b64encode((ROOT / "assets/portrait@2x.png").read_bytes()).decode()
    roles = " · ".join(ident["roles"])
    st = "".join(f'<div><b>{n}</b><span>{e(t)}</span></div>' for n, t in stats)
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Noto+Sans+SC:wght@500;900&family=JetBrains+Mono:wght@500&display=swap" rel="stylesheet">
<style>*{{box-sizing:border-box;margin:0}}html,body{{width:1200px;height:630px;overflow:hidden}}
body{{background:#0b0d0c;color:#eceae4;font-family:Inter,"Noto Sans SC",sans-serif;position:relative}}
.zhbg{{position:absolute;right:-30px;top:-70px;font:900 330px/1 "Noto Sans SC";color:#5ddc9a;opacity:.07;writing-mode:vertical-rl;letter-spacing:-.05em}}
.grid{{position:absolute;inset:0;background-image:linear-gradient(#ffffff08 1px,transparent 1px),linear-gradient(90deg,#ffffff08 1px,transparent 1px);background-size:30px 30px}}
.k{{position:absolute;left:72px;top:64px;font:500 18px "JetBrains Mono";letter-spacing:.16em;text-transform:uppercase;color:#5ddc9a}}
.k:before{{content:"$ ";color:#7b7f85}}
.face{{position:absolute;right:86px;top:104px;width:236px;height:236px;border-radius:50%;object-fit:cover;filter:grayscale(.25) contrast(1.05);box-shadow:0 0 0 3px #0b0d0c,0 0 0 5px #5ddc9a}}
h1{{position:absolute;left:68px;top:110px;font:800 92px/0.98 Inter;letter-spacing:-.045em}}h1 span{{display:block;color:#5ddc9a}}
.aka{{position:absolute;left:72px;top:318px;font:500 26px "Noto Sans SC";color:#aeb2b8}}.aka b{{color:#eceae4;font-weight:900}}
.roles{{position:absolute;left:72px;top:362px;font:600 25px Inter;color:#eceae4}}
.st{{position:absolute;left:72px;right:72px;bottom:58px;display:flex;gap:46px;border-top:1px solid #2b2f33;padding-top:22px}}
.st div{{display:flex;flex-direction:column;max-width:210px}}.st b{{font:800 46px/1 Inter;color:#eceae4}}.st span{{font-size:16.5px;line-height:1.3;color:#9b9ea4;margin-top:6px}}
.url{{position:absolute;right:86px;top:368px;font:500 17px "JetBrains Mono";color:#7b7f85}}</style></head><body>
<div class="grid"></div><div class="zhbg">{e(ident["zh"])}</div><div class="k">{e(hero["kicker"])}</div>
<h1>{e(ident["first"])}<span>{e(ident["last"])}</span></h1>
<p class="aka"><b>{e(ident["nick"])}</b> · {e(ident["zh"])} <small>{e(ident["zh_note"])}</small></p><p class="roles">{e(roles)}</p>
<img class="face" src="data:image/png;base64,{face}"><div class="url">fabio.pietrosanti.it</div><div class="st">{st}</div></body></html>"""


def main() -> int:
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or sys.exit("needs google-chrome")
    tmp = Path(tempfile.mkdtemp())
    for lang in ("en", "zh"):
        src, png = tmp / f"{lang}.html", tmp / f"{lang}.png"
        src.write_text(card(lang), "utf-8")
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--hide-scrollbars", "--force-device-scale-factor=1",
                        "--virtual-time-budget=8000", "--window-size=1200,630", f"--screenshot={png}", f"file://{src}"], check=True, capture_output=True)
        subprocess.run(["convert", str(png), "-strip", "-quality", "86", "-sampling-factor", "4:2:0", str(ROOT / f"assets/og-{lang}.jpg")], check=True)
    shutil.rmtree(tmp)
    print("wrote assets/og-en.jpg, assets/og-zh.jpg")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
