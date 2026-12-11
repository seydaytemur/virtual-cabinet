"""Print deck.html to out/<name>.pdf with headless Edge/Chrome and write PNG previews.

usage: .venv/Scripts/python build.py [name]     (default name: pitch)
"""
import shutil
import subprocess
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
PREVIEW = OUT / "preview"
BROWSERS = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
]


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "pitch"
    pdf = OUT / f"{name}.pdf"
    browser = next(b for b in BROWSERS if Path(b).exists())
    PREVIEW.mkdir(parents=True, exist_ok=True)
    for old in PREVIEW.glob("page*.png"):
        old.unlink()
    profile = OUT / ".browser-profile"
    tmp = OUT / f"{name}.tmp.pdf"
    subprocess.run(
        [
            browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
            "--allow-file-access-from-files", "--virtual-time-budget=10000",
            f"--user-data-dir={profile}", f"--print-to-pdf={tmp}",
            (ROOT / "deck.html").as_uri(),
        ],
        check=True, capture_output=True,
    )
    shutil.move(tmp, pdf)
    doc = pymupdf.open(pdf)
    fonts = sorted({f[3] for p in doc for f in p.get_fonts()})
    print(f"{pdf}  pages={doc.page_count}  fonts={fonts}")
    for i, page in enumerate(doc, 1):
        png = PREVIEW / f"page{i:02d}.png"
        page.get_pixmap(dpi=110).save(png)
        print("preview", png)


if __name__ == "__main__":
    main()
