"""Bake Liberty's panoramic street map and stencil bottle with tools/elixirs.py."""
from math import cos, radians, sin
from PIL import Image, ImageDraw


def streets():
    # Three screens of invented New York blocks. The join lies in open water.
    scale = 3
    tile = Image.new('RGB', (1536 * scale, 256 * scale), '#08090a')
    pen = ImageDraw.Draw(tile)

    def points(path):
        return [(round(x * scale), round(y * scale)) for x, y in path]

    def line(path, color, width):
        pen.line(points(path), color, round(width * scale), joint='curve')

    def district(shore, angle, block, street):
        mask = Image.new('L', tile.size)
        ImageDraw.Draw(mask).polygon(points(shore), 255)
        x0, y0, x1, y1 = mask.getbbox()
        patch = Image.new('RGB', (x1-x0, y1-y0), '#212326')
        roads = ImageDraw.Draw(patch)
        c, s = cos(radians(angle)), sin(radians(angle))

        def xy(x, y):
            return (round(scale * (x*c - y*s)), round(scale * (y*c + x*s)))

        for i in range(-110, 111):
            major = i % 6 == 0
            roads.line([xy(-850, i*street), xy(850, i*street)],
                       '#989899' if major else '#595b60', 5 if major else 2)
        for i in range(-50, 51):
            roads.line([xy(i*block, -850), xy(i*block, 850)], '#82858a', 4)
        tile.paste(patch, (x0, y0), mask.crop((x0, y0, x1, y1)))
        line(shore + shore[:1], '#797b7f', 1)

    district([(32,-5),(400,-5),(396,40),(367,64),(371,107),(330,136),
              (307,209),(310,261),(77,261),(59,172),(83,144),(79,89)], -27, 21, 9)
    district([(440,-5),(920,-5),(884,56),(855,84),(828,152),(790,178),
              (767,227),(767,261),(475,261),(454,225),(418,212),(397,129)], 16, 19, 8)
    # Long avenues, short cross streets and a tapering tip between the rivers.
    district([(979,-5),(1124,-5),(1061,82),(1031,96),(1011,151),(974,165),
              (946,165),(894,216),(865,226),(865,197),(896,157),(900,124)], 30, 16, 5)
    district([(1185,-5),(1508,-5),(1488,67),(1500,96),(1473,163),(1478,261),
              (933,261),(949,212),(1007,197),(1052,178),(1062,147),
              (1134,134),(1124,110),(1090,100)], -19, 23, 8)
    district([(1057,184),(1129,165),(1166,198),(1195,261),(1052,261)], 36, 18, 7)
    for x, y in [(883,162),(925,83),(821,153),(871,55),(984,196),(356,100)]:
        for j in range(5):
            line([(x+j*4,y-j*7),(x+j*4-10,y-j*7-5)], '#505256', 3)
    for park in [[(1030,-6),(1065,-6),(1022,63),(997,49)],
                 [(580,57),(621,69),(610,108),(569,96)],
                 [(1254,94),(1290,82),(1306,126),(1268,139)]]:
        pen.polygon(points(park), '#101315', '#83868a', 3)

    # Expressways, waterfront drives and double-deck bridges.
    for road in [
        [(86,204),(144,147),(233,109),(272,53),(352,32),(413,44),(489,96),(578,118),(660,198),(777,230)],
        [(451,233),(485,173),(510,158),(592,123),(661,60),(729,28),(834,36),(912,59),(978,46)],
        [(589,-5),(617,34),(688,63),(724,96),(843,128),(930,151)],
        [(785,253),(820,181),(880,99),(903,62),(933,0)],
        [(884,214),(938,158),(985,152),(1002,139),(1026,90),(1057,77),(1113,-4)],
        [(944,141),(991,192),(1033,231),(1093,247)],
        [(970,119),(1054,153),(1143,146),(1236,83),(1324,76),(1421,-5)],
        [(1050,46),(1118,65),(1180,34),(1327,26),(1372,48),(1403,113),(1474,143)],
        [(950,236),(1045,201),(1067,169),(1148,161),(1261,128),(1393,179),(1441,253)],
        [(64,32),(185,82),(214,133),(285,167),(314,219)]]:
        line(road, '#090a0b', 5)
        line(road, '#a6a6a6', 3)
        line(road, '#34363a', 1)

    # Keep the route near the top of the panorama so the narrow timeline sees it too.
    route = [(0,49),(93,49),(143,24),(154,46),(203,21),(231,76),(271,54),
             (352,32),(413,44),(455,72),(514,89),(530,34),(617,58),(670,61),
             (729,28),(834,36),(912,59),(971,48),(992,12),(1019,28),(1000,62),
             (1050,46),(1118,65),(1180,34),(1260,30),(1275,73),(1324,76),
             (1372,33),(1429,13),(1441,49),(1536,49)]
    line(route, '#17120c', 6)
    line(route, '#ffae20', 2.6)
    for x, y in [route[i] for i in (4, 8, 12, 17, 22, 26)]:
        pen.ellipse(points([(x-5,y-5),(x+5,y+5)]), '#111111', '#fff', 6)
    return tile.resize((1536, 256), Image.Resampling.LANCZOS)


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
