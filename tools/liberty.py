"""Bake Liberty's static street tile and stencil bottle with tools/elixirs.py."""
from PIL import Image, ImageDraw


def streets():
    tile = Image.new('RGB', (512, 256), '#090909')
    islands = [
        (-21, [(0, 0), (131, 0), (159, 51), (117, 96), (151, 144), (119, 177), (153, 256), (0, 256)]),
        (12, [(191, 0), (349, 0), (312, 92), (285, 116), (255, 198), (213, 226),
              (180, 213), (177, 158), (203, 99), (178, 77)]),
        (-8, [(389, 0), (512, 0), (512, 256), (286, 256), (323, 175), (311, 139),
              (351, 99), (340, 67)]),
    ]
    pen = ImageDraw.Draw(tile)
    for angle, shore in islands:
        grid = Image.new('RGB', (640, 640), '#222222')
        roads = ImageDraw.Draw(grid)
        for i in range(0, 640, 11):
            roads.line((0, i, 640, i), '#959595' if i % 55 == 0 else '#666666', 2 if i % 55 == 0 else 1)
        for i in range(0, 640, 21):
            roads.line((i, 0, i, 640), '#848484', 2)
        mask = Image.new('L', tile.size)
        ImageDraw.Draw(mask).polygon(shore, 255)
        tile.paste(grid.rotate(angle, Image.Resampling.BICUBIC).crop((64, 192, 576, 448)), mask=mask)
        pen.line(shore + shore[:1], '#999999', 2)
    for road in [[(0, 31), (53, 52), (138, 24), (210, 52), (277, 34), (334, 49), (441, 19), (512, 31)],
                 [(0, 150), (63, 175), (139, 147), (217, 168), (315, 145), (375, 173), (512, 150)],
                 [(37, 0), (82, 98), (62, 159), (96, 256)], [(263, 0), (230, 144), (198, 206)]]:
        pen.line(road, '#101010', 6)
        pen.line(road, '#aaa', 2)
    route = [(0, 42), (42, 29), (53, 52), (104, 35), (123, 74), (201, 103),
             (240, 103), (253, 43), (277, 34), (334, 49), (411, 27), (441, 57), (512, 42)]
    pen.line(route, '#131313', 9)
    pen.line(route, '#ffb022', 5)
    for x, y in [route[2], route[6], route[10], (89, 105), (285, 66), (369, 127), (217, 168)]:
        pen.ellipse((x-10, y-10, x+10, y+10), 'white', '#080808', 3)
        pen.polygon([(x, y-5), (x+4, y+4), (x, y+2), (x-4, y+4)], '#111111')
    # Mirror a narrow strip of blocks across the tile join.
    tile.paste(tile.crop((0, 0, 10, 256)).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (502, 0))
    return tile


def stencil():
    icon = Image.new('RGBA', (112, 192))
    pen = ImageDraw.Draw(icon)
    pen.polygon([(26, 8), (86, 8), (86, 36), (78, 36), (78, 67), (106, 96),
                 (106, 171), (92, 186), (20, 186), (6, 171), (6, 96), (34, 67),
                 (34, 36), (26, 36)], '#111111', 'white', 9)
    pen.rectangle((26, 32, 86, 42), 'white')
    pen.polygon([(22, 119), (90, 102), (90, 164), (84, 170), (28, 170), (22, 164)], '#ffb022')
    pen.line([(31, 104), (50, 85), (50, 57)], 'white', 7)
    return icon
