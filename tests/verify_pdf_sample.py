"""Run a two-page photo and mixed-PDF sample in a temporary directory.

Requires Pillow, ReportLab, Poppler (pdfunite, pdftotext, pdftoppm),
Tesseract with eng, and a readable TrueType font passed as argument.
"""

import argparse
import hashlib
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas


FORMULA = "Degree sum = 2 x edge count"


def tool(*args):
    return subprocess.check_output(args, text=True)


def photo(n, font, workdir):
    image = Image.new("RGB", (1200, 1600), "white")
    draw = ImageDraw.Draw(image)
    draw.text((110, 115), f"Graph Theory - Page {n}", font=font, fill="black")
    draw.text((110, 210), FORMULA, font=font, fill="black")
    draw.rectangle((110, 360, 950, 1450), outline="black", width=5)
    if n == 2:
        image = image.rotate(90, expand=True)
    path = workdir / f"photo-{n}.jpg"
    image.save(path, quality=96)
    return path


def check_text(text, page):
    assert f"Graph Theory - Page {page}" in text and FORMULA in text, text


def verify(workdir, font, compare_ocrmypdf):
    originals = [photo(n, font, workdir) for n in (1, 2)]
    checksums = [hashlib.sha256(p.read_bytes()).digest() for p in originals]
    with Image.open(originals[0]) as a, Image.open(originals[1]) as b:
        pages = [im.crop((20, 20, 1180, 1580)) for im in (a, b.rotate(-90, expand=True))]
    combined = workdir / "图论作业.pdf"
    pages[0].save(combined, save_all=True, append_images=pages[1:], resolution=144)
    rasters = workdir / "merged"
    tool("pdftoppm", "-r", "144", "-png", combined, rasters)
    renders = sorted(workdir.glob("merged-*.png"))
    assert len(renders) == 2
    for n, render in enumerate(renders, start=1):
        with Image.open(render) as im:
            assert im.size == (1160, 1560), im.size
            x0, y0, x1, y1 = im.convert("L").point(lambda p: 255 if p < 100 else 0).getbbox()
            assert 0 < x0 < x1 < im.width and 0 < y0 < y1 < im.height
        check_text(tool("tesseract", render, "stdout", "-l", "eng"), n)

    text_page = workdir / "text.pdf"
    c = canvas.Canvas(str(text_page), pagesize=(580, 780))
    c.setFont("Helvetica", 24)
    c.drawString(55, 720, "Graph Theory - Page 1")
    c.drawString(55, 675, FORMULA)
    c.save()
    scan = workdir / "scan.pdf"
    pages[1].save(scan, resolution=144)
    mixed = workdir / "mixed.pdf"
    tool("pdfunite", text_page, scan, mixed)
    page_one = tool("pdftotext", "-f", "1", "-l", "1", mixed, "-")
    check_text(page_one, 1)
    assert not tool("pdftotext", "-f", "2", "-l", "2", mixed, "-").strip()
    raster = workdir / "scan-page"
    tool("pdftoppm", "-f", "2", "-l", "2", "-r", "180", "-singlefile", "-png", mixed, raster)
    recognized = workdir / "recognized"
    tool("tesseract", raster.with_suffix(".png"), recognized, "-l", "eng", "pdf")
    result = workdir / "result.pdf"
    tool("pdfunite", text_page, recognized.with_suffix(".pdf"), result)
    assert tool("pdftotext", "-f", "1", "-l", "1", result, "-") == page_one
    check_text(tool("pdftotext", "-f", "2", "-l", "2", result, "-"), 2)
    assert page_one.count(FORMULA) == 1
    info = dict(line.split(":", 1) for line in tool("pdfinfo", result).splitlines() if ":" in line)
    assert int(info["Pages"]) == 2
    assert checksums == [hashlib.sha256(p.read_bytes()).digest() for p in originals]
    if compare_ocrmypdf:
        alternative = workdir / "ocrmypdf.pdf"
        tool("ocrmypdf", "--skip-text", "--optimize", "0", "--output-type", "pdf",
             "-l", "eng", mixed, alternative)
        assert tool("pdftotext", "-f", "1", "-l", "1", alternative, "-") == page_one
        check_text(tool("pdftotext", "-f", "2", "-l", "2", alternative, "-"), 2)
        print("OCRmyPDF also preserved existing text and recognized the scan.")
    print("Two photos merged in order. Existing text preserved. Scan OCR passed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("font", help="Path to a TrueType font such as DejaVuSans.ttf")
    parser.add_argument("--compare-ocrmypdf", action="store_true", help="Check the same input with OCRmyPDF")
    args = parser.parse_args()
    with TemporaryDirectory() as directory:
        verify(Path(directory), ImageFont.truetype(args.font, 48), args.compare_ocrmypdf)
