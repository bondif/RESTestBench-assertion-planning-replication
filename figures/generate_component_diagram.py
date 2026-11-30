"""Generate the component/data-flow figure for the revision manuscript."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


OUT = Path(__file__).resolve().parent / "component_architecture_v2.png"


def find_font(*paths):
    return next((p for p in map(Path, paths) if p.exists()), Path(paths[-1]))


REGULAR = find_font(
    "C:/Windows/Fonts/segoeui.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
)
BOLD = find_font(
    "C:/Windows/Fonts/segoeuib.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
)


def f(size, bold=False):
    return ImageFont.truetype(str(BOLD if bold else REGULAR), size)


INK = "#14273a"
SUB = "#3d5368"
BLUE = "#e8f1fb"
BLUE_EDGE = "#6596c9"
ORANGE = "#fff1e3"
ORANGE_EDGE = "#e3974d"
GRAY = "#f1f3f5"
GRAY_EDGE = "#98a5b1"
ARROW = "#344f69"


image = Image.new("RGB", (2500, 1510), "white")
d = ImageDraw.Draw(image)


def box(x, y, title, lines, fill, outline):
    w, h = 620, 280
    d.rounded_rectangle((x, y, x + w, y + h), radius=27,
                        fill=fill, outline=outline, width=5)
    d.text((x + 28, y + 22), title, font=f(43, True), fill=INK)
    for i, line in enumerate(lines):
        d.text((x + 28, y + 100 + 48 * i), line, font=f(33), fill=SUB)


def flow(points, label, label_xy, size=29):
    from math import atan2, cos, sin, pi
    d.line(points, fill=ARROW, width=6, joint="curve")
    x0, y0 = points[-2]
    x1, y1 = points[-1]
    a = atan2(y1 - y0, x1 - x0)
    left = (x1 - 25 * cos(a) + 18 * cos(a + pi / 2),
            y1 - 25 * sin(a) + 18 * sin(a + pi / 2))
    right = (x1 - 25 * cos(a) + 18 * cos(a - pi / 2),
             y1 - 25 * sin(a) + 18 * sin(a - pi / 2))
    d.polygon([(x1, y1), left, right], fill=ARROW)
    d.text(label_xy, label, font=f(size, True), fill=ARROW)


d.text((80, 28), "Study components and data flows", font=f(59, True), fill=INK)

xs = (80, 940, 1800)
y1, y2, y3 = 155, 620, 1100

box(xs[0], y1, "RESTestBench inputs",
    ["Requirement text", "OpenAPI specification"],
    BLUE, BLUE_EDGE)
box(xs[1], y1, "Python adapter",
    ["Method-specific prompts", "JSON parsing; span check", "Test and trace archival"],
    ORANGE, ORANGE_EDGE)
box(xs[2], y1, "Groq endpoints",
    ["Plan inference", "Pytest-code inference"],
    GRAY, GRAY_EDGE)

box(xs[0], y2, "Generation archive",
    ["Pytest files; plans", "Prompts; model responses", "Run settings"],
    ORANGE, ORANGE_EDGE)
box(xs[1], y2, "RESTestBench runner",
    ["Unmodified service", "Requirement-linked mutants", "Test execution and scoring"],
    BLUE, BLUE_EDGE)
box(xs[2], y2, "Outcome archive",
    ["Original-service pass/fail", "Mutants killed; case scores"],
    ORANGE, ORANGE_EDGE)

box(xs[0], y3, "Provenance audit",
    ["Quote-to-requirement match", "Plan in code-stage prompt"],
    ORANGE, ORANGE_EDGE)
box(xs[1], y3, "Paired analysis",
    ["Mutation and non-pass effects", "Bootstrap intervals"],
    ORANGE, ORANGE_EDGE)
box(xs[2], y3, "Random forest + SHAP",
    ["Post hoc outcome prediction", "Factor attributions"],
    ORANGE, ORANGE_EDGE)

flow([(700, 270), (940, 270)], "text + OpenAPI", (705, 224), 27)
flow([(1560, 265), (1800, 265)], "prompts", (1620, 218), 27)
flow([(1800, 355), (1560, 355)], "plan + code", (1580, 366), 27)
flow([(1160, 435), (1160, 515), (390, 515), (390, 620)],
     "tests + plans + traces", (575, 466), 28)
flow([(700, 755), (940, 755)], "pytest", (765, 709), 28)
flow([(1560, 755), (1800, 755)], "results", (1615, 709), 28)
flow([(390, 900), (390, 1100)],
     "plans + prompts", (412, 985), 28)
flow([(1910, 900), (1910, 998), (1250, 998), (1250, 1100)],
     "case scores", (1440, 947), 28)
flow([(2220, 900), (2220, 1100)],
     "cases + factors", (2022, 1018), 28)

d.rounded_rectangle((80, 1420, 2420, 1485), radius=18, fill=GRAY)
for x, fill, edge, label in (
    (130, BLUE, BLUE_EDGE, "Public benchmark"),
    (810, ORANGE, ORANGE_EDGE, "Study components and artifacts"),
    (1760, GRAY, GRAY_EDGE, "External inference service"),
):
    d.ellipse((x, 1436, x + 30, 1466), fill=fill, outline=edge, width=4)
    d.text((x + 43, 1431), label, font=f(30), fill=SUB)

image.save(OUT, dpi=(300, 300))
