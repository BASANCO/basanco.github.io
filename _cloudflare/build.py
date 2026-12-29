"""Cloudflare build for basanco.org. Run from the repository root: python3 _cloudflare/build.py
Copies the published site (the same files GitHub Pages serves) into _cloudflare/public/ and points its
full https://basanco.github.io links (canonical, sharing tags, sitemap, robots) at https://basanco.org.
JavaScript settings files are copied unchanged: the TikTok and Pinterest sign-in addresses stay on
basanco.github.io until the apps list basanco.org (see TOOLS_ON_GITHUB in wrangler.jsonc)."""
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_cloudflare" / "public"
OLD, NEW = "https://basanco.github.io", "https://basanco.org"
SKIP_NAMES = {"README.md", "build.py", "make_logo.py", ".gitignore", ".nojekyll", "CNAME"}
REWRITE = {".html", ".xml", ".txt"}

if OUT.exists():
    shutil.rmtree(OUT)
copied = changed = 0
for src in sorted(ROOT.rglob("*")):
    rel = src.relative_to(ROOT)
    if not src.is_file() or rel.parts[0].startswith((".", "_")) or src.name in SKIP_NAMES or src.suffix == ".py":
        continue
    dst = OUT / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix in REWRITE:
        text = src.read_text(encoding="utf-8")
        new = text.replace(OLD, NEW)
        changed += new != text
        dst.write_text(new, encoding="utf-8")
    else:
        shutil.copy2(src, dst)
    copied += 1
if not (OUT / "index.html").exists():
    raise SystemExit("build failed: no index.html")
print(f"basanco.org build: {copied} files in {OUT.relative_to(ROOT)}, {changed} with links moved to {NEW}")
