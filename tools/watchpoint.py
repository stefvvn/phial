"""Watchpoint's bottle, for tools/elixirs.py: a white flask with an orange cap that holds blue facets."""
from PIL import Image, ImageDraw


def flask():
    scale = 4
    im = Image.new('RGBA', (112 * scale, 192 * scale))
    pen = ImageDraw.Draw(im)

    def shape(points, fill):
        pen.polygon([(round(x * scale), round(y * scale)) for x, y in points], fill)

    # Its edge is ink, so it stands out in a light header and on a light taskbar, and white inside, for the dark ones.
    shape([(27, 2), (85, 2), (91, 8), (91, 37), (82, 45), (82, 68), (110, 98), (110, 175), (95, 190),
           (17, 190), (2, 175), (2, 98), (30, 68), (30, 45), (21, 37), (21, 8)], '#14213a')
    shape([(37, 44), (75, 44), (75, 71), (103, 101), (103, 172), (92, 183), (20, 183), (9, 172), (9, 101), (37, 71)], '#ffffff')
    shape([(29, 9), (83, 9), (83, 35), (77, 40), (35, 40), (29, 35)], '#f06414')
    shape([(29, 9), (83, 9), (29, 26)], '#ff8a42')
    # The elixir in four facets, with the cyan edge on top.
    left, right, top, foot = 17, 95, 112, 175
    shape([(left, top), (right, top), (right, 168), (88, foot), (24, foot), (left, 168)], '#0369d2')
    shape([(left, top), (56, top), (left, 168)], '#0a86ff')
    shape([(56, top), (right, top), (right, 150)], '#014fad')
    shape([(left, 168), (56, 128), (74, foot), (24, foot)], '#0160ae')
    shape([(left, top - 7), (right, top - 7), (right, top + 1), (left, top + 1)], '#19e9ff')
    return im.resize((112, 192), Image.Resampling.LANCZOS)
