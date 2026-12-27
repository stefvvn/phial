"""Bake Séance, Flashpoint and Rimebound using the same playback clock as Astral."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from mist import H, W, noise, x, y

ART = Path("assets/render")
ICE = np.asarray(Image.open(ART / "rimebound-ice.png").convert("RGB"), dtype=float)
TAU = 2*np.pi
rng = np.random.default_rng(733)
sparks = rng.random((19, 5))
grain = rng.normal(0, 3, (H, W))
sin, cos = np.sin, np.cos


def smoke(t, spirit):
    # Wrap each octave at the tile boundary, even after displacing the field.
    c, s = cos(t), sin(t)
    u, v = 9*x/W, 1.58*y/H-.79
    h = noise(u+.64*c, v+.7*s, 9)
    g = noise(13*x/W-.85*s, 2*v+6+.91*c, 13)
    a, b = u+.75*h, v+.51*g
    f = (noise(a+4, b+2, 9) + .47*noise(2*a+.45*c, 2*b+.6*s, 18)
         + .23*noise(4*a-s, 4*b+c, 36) + .11*noise(9*a+s, 9*b-c, 81))
    if spirit:
        w = v+.31*sin(4*TAU*u/9+t+f)+.54*f+.22*g
        z = w+.25*sin(4*TAU*u/9-t+3*v)
        q = .44+.43*g+.29*f+1.13/(1+28*w*w)+.88/(1+130*z*z)+.38/(1+370*(w+.13)**2)+.25*cos(13*z)+v*.32
        colors = ['031513', '0a5041', '52daa0', 'efffbf']
    else:
        cloud = .62*f+.26*h+.32*g
        fire = .5+.5*sin(2*TAU*u/9+f+.38*s)
        q = .36+.67*abs(cloud)+.25*g+.22*h+.81*fire/(1+6*(v-.42*f)**2)+.25/(1+30*(b+.2*g)**2)
        colors = ['0a0f15', '464951', 'd4510c', 'ffa42d']
    channels = zip(*(bytes.fromhex(color) for color in colors))
    return np.stack([np.interp(q, range(4), ch) for ch in channels], -1)+grain[..., None]


def skyline():
    """The left edge halves a tower. Its mirror image, behind the right end, makes it whole across tiles."""
    city = Image.open(ART / "seance-city.png").convert("RGBA")
    half = 60
    whole = Image.new("RGBA", city.size)
    whole.paste(ImageOps.mirror(city.crop((0, 0, half, city.height))), (city.width-half, 0))
    whole.alpha_composite(city)
    return whole


CITY = skyline()


def pixels(rgb):
    return np.clip(rgb, 0, 255).round().astype(np.uint8)


def ectoplasm(t):
    """Smoke printed with ink dots."""
    rgb = smoke(t, True)
    rgb[::2, ::2] *= .77
    return rgb


def seance(t):
    t %= TAU
    rgb = ectoplasm(t)
    # Green backlight behind the skyline.
    rgb += (np.array([109, 255, 180])-rgb)*np.clip(1.45*y/H-.6, 0, .85)[..., None]
    im = Image.fromarray(pixels(rgb)).resize(CITY.size)
    pen = ImageDraw.Draw(im, 'RGBA')
    for X, Y, radius, phase in [(190, 83, 56, 0), (543, 74, 73, 2.1), (901, 77, 54, 4.2)]:
        light = .5+.5*cos(t+phase)
        brass = (255, 213, 135, int(66+120*light))
        for n in range(44):
            angle = TAU*n/44+t*8/44
            dx, dy = radius*cos(angle), radius*sin(angle)
            inner = .71 if n % 4 else .55
            pen.line((X+dx*inner, Y+dy*inner, X+dx, Y+dy), brass, 2)
        r = .88*radius
        pen.ellipse((X-r, Y-r, X+r, Y+r), outline=brass, width=2)
        if X != 543:
            for offset in (0, np.pi):
                pen.polygon([(X+39*sin(t+offset+n*TAU/3), Y+39*cos(t+offset+n*TAU/3))
                             for n in range(3)], outline=brass, width=2)
            continue
        opened = .04+.96*min(1, light*3)
        for radius, color in [(53, '#ffdb90'), (49, '#061714'), (42, '#a2ffd1')]:
            pen.polygon([(X+r, Y+side*(1-(r/radius)**2)*radius*.55*opened)
                         for side in (1, -1) for r in range(-side*radius, side*radius, side)], color)
        for radius, color in [(19, '#1c7558'), (12, '#031812')]:
            pen.ellipse((X-radius, Y-radius*opened, X+radius, Y+radius*opened), color)
        if opened > .6:
            pen.ellipse((X-9, Y-9, X-2, Y-2), '#fff9c8')
    im.paste(CITY, mask=CITY)
    return np.asarray(im.resize((W, H), Image.Resampling.LANCZOS))


def flashpoint(t):
    rgb = smoke(t, False)
    for p, start, speed, phase, size in sparks:
        age = (p+(2+int(3*speed))*t/TAU) % 1
        angle = np.radians(39+12*(size-.5))
        travel = 222/np.tan(angle)
        X = (start+(age-.5)*travel/1080+6*sin(2*t+TAU*phase+age*4)/1080) % 1*W
        Y = (206-age*222+4*cos(3*age+TAU*phase))*H/190
        power = min(1, age*8, (1-age)*5)*(.78+.22*cos(5*t+size*TAU))
        # Short tails share the rising path. No travelling light source.
        ix = np.arange(-12, 5)+int(X)
        iy = np.arange(-4, 10)+int(Y)
        iy = iy[(iy >= 0) & (iy < H)]
        dx, dy = ix+.5-X, iy[:, None]+.5-Y
        along = -dx*cos(angle)+dy*sin(angle)
        across = dx*sin(angle)+dy*cos(angle)
        tail = np.exp(-across**2/.48)*np.clip(1-along/(3+size*6), 0, 1)*(along > 0)
        head = np.exp(-(dx*dx+dy*dy)/.77)
        rgb[iy[:, None], ix % W] += power*(tail[..., None]*[245, 92, 11]+head[..., None]*[255, 194, 74])
    return pixels(rgb)


def glacier():
    """The softened ice at 11% blue depth, with the large cracks: one tile of it."""
    green = ICE[:, :, 1]
    strength = .11*np.clip((green-30)/55, 0, 1)*np.clip((220-green)/90, 0, 1)
    ice = ICE*(1-strength[..., None]*[2.32, 1.35, .54])
    rows, columns = ice.shape[:2]
    Y, X = np.mgrid[:rows, :1072].astype(float)
    # The picture is narrower than a tile. Bend its sides outwards, fading into ice from elsewhere in it.
    u = X-283
    out = np.maximum(np.maximum(-u, u-columns+1), 0)
    bend = out/285
    side = np.where(u < 0, out*.46+12*bend*sin(Y*.029+out*.012), columns-1-out*.46-12*bend*sin(Y*.029+out*.012))
    drop = Y+(22*sin(Y*.018+out*.02)-18)*bend

    def at(X, Y):
        return ice[np.clip(np.round(Y), 0, rows-1).astype(int), np.clip(np.round(X), 0, columns-1).astype(int)]
    mix = np.minimum(1, out/92)
    mix = (mix*mix*(3-2*mix))[..., None]
    sheet = at(np.where(out > 0, side, u), drop)*(1-mix)+at(np.where(u < 0, out*.42, 345-out*.4), Y*1.15+55)*mix
    tile = np.asarray(Image.fromarray(pixels(sheet[102:209])).resize((W, H), Image.Resampling.LANCZOS), dtype=float)
    # Both ends become alike, so tiles join without a seam.
    edge = np.clip((40-np.minimum(x, W-x))/80, 0, .5)
    return tile+(tile[:, ::-1]-tile)*edge[..., None]


GLACIER = glacier()


def rimebound(t):
    # The ice stands still. Only the reflection moves, and barely.
    distance = (x+.6*y-255-22*sin(t))/W
    sheen = np.interp(distance, [-.31, -.22, -.12, -.025, .07, .16, .25], [0, 5, 22, 2, 0, 9, 0])
    return pixels(GLACIER+(np.array([190, 236, 255])-GLACIER)*sheen[..., None]/255)
