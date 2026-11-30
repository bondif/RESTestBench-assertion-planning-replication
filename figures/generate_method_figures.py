"""Generate the two method diagrams used in the revision manuscript."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).resolve().parent
def first_font(*paths):
    return next((p for p in map(Path, paths) if p.exists()), Path(paths[-1]))


FONT = first_font(
    "C:/Windows/Fonts/segoeui.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)
BOLD = first_font(
    "C:/Windows/Fonts/segoeuib.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)
INK = "#15283c"
MUTED = "#42586d"
BLUE = "#e8f1fb"
BLUE_EDGE = "#6596c9"
ORANGE = "#fff1e3"
ORANGE_EDGE = "#e3974d"
GRAY = "#f1f3f5"
GRAY_EDGE = "#98a5b1"
GREEN = "#eaf5ed"
GREEN_EDGE = "#6eab7b"


def font(size, bold=False):
    return ImageFont.truetype(str(BOLD if bold else FONT), size)


def canvas(height=1080):
    image = Image.new("RGB", (2400, height), "white")
    return image, ImageDraw.Draw(image)


def card(draw, box, title, lines, fill, border, title_size=45, line_size=35):
    draw.rounded_rectangle(box, radius=28, fill=fill, outline=border, width=5)
    x0, y0, x1, _ = box
    draw.text((x0 + 28, y0 + 23), title, font=font(title_size, True), fill=INK)
    for i, line in enumerate(lines):
        draw.text((x0 + 28, y0 + 91 + i * 49), line, font=font(line_size), fill=MUTED)


def arrow(draw, start, end, color=INK, width=6):
    from math import atan2, cos, sin, pi
    draw.line((start, end), fill=color, width=width)
    angle = atan2(end[1] - start[1], end[0] - start[0])
    wing = 20
    left = (end[0] - 27 * cos(angle) + wing * cos(angle + pi / 2),
            end[1] - 27 * sin(angle) + wing * sin(angle + pi / 2))
    right = (end[0] - 27 * cos(angle) + wing * cos(angle - pi / 2),
             end[1] - 27 * sin(angle) + wing * sin(angle - pi / 2))
    draw.polygon([end, left, right], fill=color)


def note(draw, xy, text, size=31, color=MUTED):
    draw.text(xy, text, font=font(size, True), fill=color)


def relationships():
    im, d = canvas()
    d.text((80, 32), "Evidence, generated tests, and fault detection",
           font=font(55, True), fill=INK)
    xs = [70, 655, 1240, 1825]
    w = 470
    top = (150, 390)
    bottom = (620, 860)
    card(d, (xs[0], *top[:1], xs[0] + w, top[1]), "Requirement", ["One selected text", "and OpenAPI specification"], BLUE, BLUE_EDGE)
    card(d, (xs[1], top[0], xs[1] + w, top[1]), "Plan pairs", ["Each: one quotation", "+ one proposed claim"], ORANGE, ORANGE_EDGE)
    card(d, (xs[2], top[0], xs[2] + w, top[1]), "Code prompt", ["Requirement + OpenAPI", "+ accepted plan"], ORANGE, ORANGE_EDGE)
    card(d, (xs[3], top[0], xs[3] + w, top[1]), "Generated test", ["0..N executable", "assertions in pytest"], GREEN, GREEN_EDGE)
    for i in range(3):
        arrow(d, (xs[i] + w + 7, 270), (xs[i + 1] - 10, 270))
    note(d, (553, 220), "1 : 0..N", 27)
    note(d, (1138, 220), "0..N : 1", 27)
    note(d, (1726, 220), "1 : 0..1", 27)
    card(d, (xs[3], bottom[0], xs[3] + w, bottom[1]), "Unmodified service", ["Test must pass for", "mutation credit"], BLUE, BLUE_EDGE)
    card(d, (xs[2], bottom[0], xs[2] + w, bottom[1]), "Linked mutants", ["Run passing test on", "M linked mutants"], BLUE, BLUE_EDGE)
    card(d, (xs[1], bottom[0], xs[1] + w, bottom[1]), "Fault detection", ["K mutants killed", "mutation score K / M"], GREEN, GREEN_EDGE)
    card(d, (xs[0], bottom[0], xs[0] + w, bottom[1]), "Study outcomes", ["Mean score across", "103 requirements"], GRAY, GRAY_EDGE)
    arrow(d, (xs[3] + w // 2, top[1] + 8), (xs[3] + w // 2, bottom[0] - 10))
    for i in (3, 2, 1):
        arrow(d, (xs[i] - 9, 740), (xs[i - 1] + w + 9, 740))
    note(d, (1738, 695), "1 : M", 28)
    d.rounded_rectangle((80, 925, 2320, 1023), radius=22, fill=GRAY)
    d.text((112, 948),
           "Verified: quotation appears in requirement; accepted plan reaches code prompt.",
           font=font(34, True), fill=INK)
    d.text((112, 994),
           "The audit does not establish a claim-to-final-assertion mapping.",
           font=font(29), fill=MUTED)
    im.save(OUT / "method_relationships.png", dpi=(300, 300))


def workflow():
    im, d = canvas(960)
    d.text((80, 32), "Quotation-conditioned generation and evaluation",
           font=font(55, True), fill=INK)
    xs = [70, 655, 1240, 1825]
    w = 505
    y1, y2 = 155, 625
    boxes = [
        (xs[0], y1, xs[0] + w, y1 + 275),
        (xs[1], y1, xs[1] + w, y1 + 275),
        (xs[2], y1, xs[2] + w, y1 + 275),
        (xs[3], y1, xs[3] + w, y1 + 275),
        (xs[3], y2, xs[3] + w, y2 + 275),
        (xs[2], y2, xs[2] + w, y2 + 275),
        (xs[1], y2, xs[1] + w, y2 + 275),
        (xs[0], y2, xs[0] + w, y2 + 275),
    ]
    items = [
        ("1  Benchmark input", ["RESTestBench supplies", "requirement and OpenAPI", "specification"], BLUE, BLUE_EDGE),
        ("2  Prepare prompt", ["Python adapter selects", "quotation-plan schema", "and builds prompt"], ORANGE, ORANGE_EDGE),
        ("3  Generate plan", ["Groq model returns JSON", "claim–quotation pairs"], GRAY, GRAY_EDGE),
        ("4  Verify evidence", ["Python adapter parses JSON", "and checks exact spans", "against requirement"], ORANGE, ORANGE_EDGE),
        ("5  Build code prompt", ["Python adapter adds plan", "to requirement and", "OpenAPI specification"], ORANGE, ORANGE_EDGE),
        ("6  Generate pytest", ["Groq model returns test", "source; adapter archives", "responses and files"], GRAY, GRAY_EDGE),
        ("7  Execute tests", ["RESTestBench runs test on", "unmodified service, then", "linked mutants"], BLUE, BLUE_EDGE),
        ("8  Analyze outcomes", ["Scripts calculate score,", "non-pass rate, paired", "contrasts, trace audit"], GREEN, GREEN_EDGE),
    ]
    for box, (title, lines, fill, edge) in zip(boxes, items):
        card(d, box, title, lines, fill, edge, title_size=40, line_size=32)
    for i in range(3):
        arrow(d, (boxes[i][2] + 7, 292), (boxes[i + 1][0] - 10, 292))
    arrow(d, (xs[3] + w // 2, y1 + 283), (xs[3] + w // 2, y2 - 10))
    for i in range(4, 7):
        arrow(d, (boxes[i][0] - 9, 763), (boxes[i + 1][2] + 9, 763))
    im.save(OUT / "method_workflow.png", dpi=(300, 300))


if __name__ == "__main__":
    relationships()
    workflow()
