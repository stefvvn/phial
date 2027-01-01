"""Bake the themed elixirs. Run from the repository root with uv run --with numpy --with pillow python tools/elixirs.py."""
import io
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageOps

from game_elixirs import ART, ectoplasm, pixels, seance, flashpoint, rimebound
from liberty import stencil, streets
from watchpoint import flask as watchpoint
from mist import FRAMES, H, W, dust, noise, x, y


def frame(cloud, t):
    # Integer periods horizontally, one revolution per ten seconds.
    sin, cos = np.sin, np.cos
    c, s = cos(t), sin(t)
    u, v = 9*x/W, 1.36*y/H-.68
    h = noise(u+.54*c, v+.6*s, 9)
    g = noise(13*x/W-.65*s, 2*v+6+.72*c, 13)
    a, b = u+.57*h, v+.44*g
    f = (noise(a+4, b+2, 9) + .4*noise(2*a+.4*c, 2*b+.6*s, 18)
         + .18*noise(4*a-s, 4*b+c, 36))
    angle = 2*np.pi*x/W
    if cloud:
        w = 2.4*v+.72*sin(2*angle+t)+.9*f+.5*g
        z = 1.7*v+.46*cos(3*angle-t)+.65*g-.38*f
        q = 1.78+.61*cos(2*w)+.3*f+.27*sin(2.7*z)+.19*cos(6*w+.3*f)
        colors = ['7085ac', 'b1c2de', 'edeff7', 'fffbed']
    else:
        w = noise(13*x/W+.6*f+.32*sin(v*4+t), v+.7*s+7, 13)+.43*f
        q = .52+1.39/(1+17*w*w)+.51*g+.23*f+.3*v+.13*sin(16*w)+.4/(1+21*(w-.54*h)**2)
        colors = ['03231c', '086043', '7bc94d', 'fff2a6']
    rgb = np.stack([np.interp(q, range(4), channel) for channel in
                    zip(*(bytes.fromhex(color) for color in colors))], -1)
    if not cloud:
        # Pollen rises through the sap, fading out at the surface.
        for px, py, size, phase, _ in dust[:86]:
            p = (py-t/(2*np.pi)) % 1
            mx, my = px*W+7*sin(t+phase*6), p*H
            ix, iy = np.arange(-4, 5)+int(mx), np.arange(-4, 5)+int(my)
            iy = iy[(iy >= 0) & (iy < H)]
            r = (ix+.5-mx)**2 + (iy[:, None]+.5-my)**2
            light = (.65+.35*sin(3*t+phase*6))*min(1, 18*p, 18*(1-p))
            glow = np.exp(-r/(.5+size))+.16*np.exp(-r/6)
            rgb[iy[:, None], ix % W] += (light*glow)[..., None]*[255, 207, 73]
        # Fronds sway in place, without crossing the horizontal tile boundary.
        veil = Image.new('RGBA', (W*3, H*3))
        pen = ImageDraw.Draw(veil)
        for j in range(5):
            for k in range(36):
                X = 3*(24+99*j+k*1.23)
                Y = 3*(k-4*sin(k*.10+t+j))
                if j % 2:
                    Y = H*3-Y
                if k:
                    pen.line([last, (X, Y)], (208, 242, 132, 130), 2)
                last = X, Y
                if k % 5 == 0 and k:
                    for side in [-1, 1]:
                        d = (.67+.8*side+.24*cos(t+.1*k+j)) * (-1 if j % 2 else 1)
                        length = (43-k)*1.05
                        dx, dy = length*cos(d), length*sin(d)
                        pen.polygon([(X, Y), (X+.5*dx-.16*dy, Y+.5*dy+.16*dx),
                                     (X+dx, Y+dy), (X+.6*dx+.13*dy, Y+.6*dy-.13*dx)],
                                    (170, 216, 106, 102))
        fern = np.asarray(veil.resize((W, H), Image.Resampling.LANCZOS))
        rgb += (fern[:, :, :3]-rgb)*fern[:, :, 3:]/255
    return np.clip(rgb, 0, 255).round().astype(np.uint8)


def bottle(cloud, liquid):
    im = Image.new('RGBA', (160, 200))
    pen = ImageDraw.Draw(im)
    rim = '#d9edff' if cloud else '#e4bf75'
    pen.rounded_rectangle((55, 38, 105, 105), 10, '#34445a' if cloud else '#163726', rim, 4)
    pen.ellipse((17, 64, 143, 192), '#354562' if cloud else '#0c3827', rim, 5)
    # Leave a clear shoulder and a heavy glass foot around the liquid.
    mask = Image.new('L', im.size)
    ImageDraw.Draw(mask).chord((25, 73, 135, 181), -32, 212, 255)
    im.paste(liquid.crop((106, 0, 232, H)).resize(im.size), (0, 0), mask)
    pen.ellipse((34, 94, 126, 103), '#fffef6' if cloud else '#bbe678')
    pen.arc((27, 77, 133, 185), 34, 146, rim, 4)
    pen.arc((32, 72, 129, 170), -26, 24, '#e1ffff', 4)
    pen.line([(58, 55), (58, 72), (42, 86)], '#ffffff', 4)
    pen.arc((28, 76, 134, 178), 195, 250, 'white', 7)
    pen.ellipse((57, 4, 103, 50), '#fafaff' if cloud else '#ba8743', rim, 5)
    pen.ellipse((64, 8, 90, 31), '#ffffff' if cloud else '#edbf77')
    pen.rounded_rectangle((46, 39, 114, 54), 6, rim)
    pen.line([(48, 46), (112, 46)], '#71592e' if not cloud else '#667b94', 4)
    pen.polygon([(80, 36), (90, 47), (80, 62), (70, 47)], 'white' if cloud else '#9ece66')
    if not cloud:
        for side in (-1, 1):
            for a, b in [(42, 38), (51, 62), (56, 158)]:
                X = 80+side*a
                pen.polygon([(X-side*20, b+13), (X-side*15, b-6), (X+side*18, b-21),
                             (X+side*9, b+3)], '#94bc55', rim, 2)
    return im


def asset(name, im, fmt='PNG'):
    buf = io.BytesIO()
    im.save(buf, fmt, quality=88, subsampling=0)
    data = buf.getvalue()
    literal = ''.join(f'\\x{b:02x}' for b in data)
    return f'pub const {name}: [u8; {len(data)}] = b"{literal}"\n'


if __name__ == '__main__':
    header = '// Generated by tools/elixirs.py.\nnamespace '
    library, tray = header+'library\n\n', header+'recorder\n\n'
    def designs():
        for name, cloud in [('ELDER', False), ('CLOUD', True)]:
            yield name, lambda t: frame(cloud, t), bottle(cloud, Image.fromarray(frame(cloud, 0)))
        for name, render in [('SEANCE', seance), ('FLASHPOINT', flashpoint), ('RIMEBOUND', rimebound)]:
            flask = Image.open(ART / (name.lower()+'.png')).convert('RGBA')
            yield name, render, flask.crop(flask.getbbox())

    def with_icons():
        for name, render, flask in designs():
            frames = [render(i*2*np.pi/FRAMES) for i in range(FRAMES)]
            assert np.array_equal(frames[0], render(2*np.pi))
            loop = asset(name+'_MIST', Image.fromarray(np.vstack(frames)), 'JPEG')
            # Buttons are too small for a skyline: they hold only the smoke.
            liquid = pixels(ectoplasm(0)) if name == 'SEANCE' else frames[0]
            fill = Image.fromarray(np.vstack((liquid, liquid[::-1]))).resize((512, 256))
            yield name, flask, loop + asset(name+'_FILL', fill, 'JPEG')
        yield 'LIBERTY', stencil(), asset('LIBERTY_FILL', streets(), 'JPEG')
        # Its facets are drawn by library/facets.blood.
        yield 'WATCHPOINT', watchpoint(), ''

    for name, flask, textures in with_icons():
        library += textures
        for height in (36, 54, 72):
            library += asset(f'{name}_CREST_{height}', ImageOps.pad(flask, (round(height*14/36), height)))
        icon = ImageOps.pad(flask, (64, 64))
        library += asset(name+'_BIG', icon)
        small = icon.resize((32, 32), Image.Resampling.LANCZOS)
        library += asset(name+'_SMALL', small)
        tray += asset(name+'_READY', small)
        tray += asset(name+'_FAILED', Image.merge('RGBA', (*([ImageOps.grayscale(small)]*3), small.getchannel('A'))))
        ImageDraw.Draw(icon).ellipse((36, 36, 62, 62), '#ff3040', '#fff7ea', 3)
        tray += asset(name+'_BUSY', icon.resize((32, 32), Image.Resampling.LANCZOS))
    for package, source in [('library', library), ('recorder', tray)]:
        Path(package, 'elixirs.blood').write_text(source, encoding='ascii', newline='\n')
