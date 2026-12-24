"""F05 Figure 1. Render saved summaries locally without reading participant files."""

import argparse
import csv
import math
import os
from pathlib import Path
import pypdfium2 as pdfium
import reportlab
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas


def require(test, message):
    if not test:
        raise ValueError(message)


def read_rows(source):
    if source.is_dir():
        source = source / "survey_estimates.csv"
    require(source.suffix.lower() == ".csv", "Expected a CSV or results directory.")
    with source.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        require(fields and len(fields) == len(set(fields)), "Check column names.")
        rows = list(reader)
    require(rows and all(None not in row and None not in row.values() for row in rows),
            "Empty or malformed CSV.")
    require(all(row.get("study", "F05") == "F05" for row in rows),
            "Input belongs to another study.")
    return select_rows(set(fields), rows)


# The keys come from the R script. Choosing measures by name makes row order immaterial.
MEASURES = {
    "Primary: leading-condition minus general consultation": "All paired reports",
    "Paired difference: self report": "Self-reports",
    "Paired difference: direct Q5 positive": "Yes at illness screen (Q5)",
}


def select_rows(fields, rows):
    required = {"estimate", "lower95", "upper95"}
    require(required <= fields, "Interval columns are missing.")
    if "measure" in fields:
        require({"status", "unit"} <= fields, "Expected the original unit and status.")
        key = "measure"
        expected = list(MEASURES)
    else:
        require(fields == required | {"label", "n"}, "Check the reviewed plot schema.")
        key = "label"
        expected = list(MEASURES.values())

    points = []
    for name in expected:
        subset = [r for r in rows if r[key] == name]
        require(len(subset) == 1, "A required category is missing or repeated.")
        row = subset[0]
        if key == "measure":
            require(row["status"] == "estimated" and row["unit"] == "percentage points",
                    "An estimate is withheld or in unexpected units.")
        limits = [float(row[k]) for k in ("lower95", "estimate", "upper95")]
        require(all(math.isfinite(v) for v in limits), "An interval is incomplete.")
        low, estimate, high = limits
        require(0 <= low < estimate < high <= 80,
                "Invalid limits or an interval outside the manuscript axis.")
        points.append((MEASURES.get(name, name), low, estimate, high))
    return points


def render(data, dest):
    fonts = Path(reportlab.__file__).parent / "fonts"
    for name, file in [("Regular", "Vera.ttf"), ("Bold", "VeraBd.ttf")]:
        pdfmetrics.registerFont(TTFont(name, str(fonts / file)))
    width, height, dpi = 462, 146, 600
    pdf_path = dest / "Figure_1.pdf"
    c = canvas.Canvas(str(pdf_path), pagesize=(width, height),
                      initialFontName="Regular", initialFontSize=9, invariant=1)
    c.setTitle("Figure 1")
    c.setAuthor("")
    c.setCreator("ReportLab")
    ink, accent, rule, grey = "#132D3F", "#085F73", "#B5C5CF", "#355265"

    def label(x, y, text, size=9, bold=False, align="left"):
        face = "Bold" if bold else "Regular"
        c.setFont(face, size)
        c.setFillColor(HexColor(ink))
        span = pdfmetrics.stringWidth(str(text), face, size)
        if align == "right":
            x -= span
        if align == "centre":
            x -= span / 2
        require(x >= 0 and x + span <= width + 0.001, "Text outside plotting area.")
        c.drawString(x, y, str(text))

    def line(x1, y1, x2, y2, colour=rule, weight=0.6):
        c.setStrokeColor(HexColor(colour))
        c.setLineWidth(weight)
        c.line(x1, y1, x2, y2)

    def point(x, y, radius):
        c.setFillColor(HexColor(accent))
        c.circle(x, y, radius, stroke=0, fill=1)

    def scale(value):
        return 148 + 3.45 * value

    label(2, 132, "Population", 9, True)
    label(459, 132, "Gap (pp)", 9, True, "right")
    for tick in range(0, 81, 20):
        x = scale(tick)
        line(x, 36, x, 125, grey if not tick else rule, 0.8 if not tick else 0.45)
        label(x, 22, tick, 9, False, "centre")
    line(148, 36, 424, 36, grey, 0.8)
    for i, (name, low, estimate, high) in enumerate(data):
        y = 110 - i * 30
        label(2, y - 3, name, 9.1, i == 0)
        line(scale(low), y, scale(high), y, accent, 1.8)
        for x in [scale(low), scale(high)]:
            line(x, y - 4, x, y + 4, accent, 1.2)
        point(scale(estimate), y, 3.8)
        label(459, y - 3, f"{estimate:.2f}", 9.1, i == 0, "right")
    label(286, 5, "Paired difference (percentage points)", 9, True, "centre")

    c.showPage()
    c.save()
    with pdfium.PdfDocument(pdf_path) as pdf:
        page = pdf[0]
        bitmap = page.render(scale=dpi / 72)
        image = bitmap.to_pil().convert("RGB")
        image.save(dest / "Figure_1.png", dpi=(dpi, dpi), optimize=True)
        bitmap.close()
        page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Local plot CSV or completed results directory")
    parser.add_argument("output", type=Path, help="New private directory outside the repository")
    args = parser.parse_args()
    try:
        os.umask(0o077)
        dest = args.output.resolve()
        require(not dest.is_relative_to(Path(__file__).resolve().parent),
                "Choose an output directory outside this code folder.")
        data = read_rows(args.input)
        dest.mkdir(mode=0o700, parents=True, exist_ok=False)
        render(data, dest)
    except FileExistsError:
        parser.error("Choose a new output directory. Existing files are never replaced.")
    except (ValueError, KeyError, OSError, csv.Error) as exc:
        parser.error(str(exc))
    print("Created Figure_1.pdf and Figure_1.png in the private output directory.")


if __name__ == "__main__":
    main()
