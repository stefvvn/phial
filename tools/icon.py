"""Cuts Astral (default) and classic Vial icons from `assets/render/`: python tools/icon.py"""
import io
import os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
S = 1024
WHITE = (255, 255, 255, 255)
ASTRAL, ASTRAL_CUTOUT, SCENE, CUTOUT, LENS = (
    Image.open(f"assets/render/{n}.png").convert("RGBA")
    for n in ("astral", "astral-cutout", "scene", "cutout", "lens")
)

def rounded(im, radius=0.2):
    mask = Image.new("L", (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, S - 1, S - 1), int(S * radius), fill=255)
    im = im.resize((S, S), Image.LANCZOS)
    im.putalpha(mask)
    return im

def lit(im, bright, colour=1.0):
    """Small pictures need more light than large ones to look the same."""
    alpha = im.getchannel("A")
    im = ImageEnhance.Color(ImageEnhance.Brightness(im.convert("RGB")).enhance(bright)).enhance(colour)
    im.putalpha(alpha)
    return im

def alone(cutout):
    """Just the bottle, filling a square."""
    l, t, r, b = cutout.getchannel("A").point(lambda a: 255 if a > 40 else 0).getbbox()
    side = max(b - t, r - l)
    x, y = (l + r - side) // 2, (t + b - side) // 2
    return cutout.crop((x, y, x + side, y + side))

def make_set(scene, cutout, crop_large, crop_mid):
    bright = Image.new("RGBA", cutout.size, (0, 0, 0, 255))
    bright.alpha_composite(cutout)
    app_im = rounded(scene.crop(crop_large))
    mid_im = rounded(bright.crop(crop_mid))
    solo = alone(cutout)

    def icon(size):
        if size > 64:
            return lit(app_im, 1.0 + 24 / size).resize((size, size), Image.LANCZOS)
        if size >= 48:
            return lit(mid_im, 1.2).resize((size, size), Image.LANCZOS)
        im = lit(solo, 1.2 + 14 / size).resize((size, size), Image.LANCZOS)
        return im.filter(ImageFilter.UnsharpMask(0.6, 60, 0))

    def recording():
        """The tray icon with a red recording dot."""
        im = icon(32).resize((S, S), Image.LANCZOS)
        d = ImageDraw.Draw(im)
        d.ellipse((480, 480, 1023, 1023), fill=(0, 0, 0, 255))
        d.ellipse((540, 540, 963, 963), fill=(255, 40, 40, 255))
        return im.resize((32, 32), Image.LANCZOS)

    return app_im, bright, icon, recording

# Astral 2C (default) and classic Vial (switchable in Settings).
astral_app, ASTRAL_BRIGHT, astral_icon, astral_recording = make_set(
    ASTRAL, ASTRAL_CUTOUT, (64, 64, 960, 960), (76, 76, 948, 948)
)
vial_app, VIAL_BRIGHT, vial_icon, vial_recording = make_set(
    SCENE, CUTOUT, (97, 108, 927, 938), (102, 116, 922, 936)
)

sizes = [16, 20, 24, 32, 40, 48, 64, 128, 256]
astral_icon(256).save("assets/phial.ico", sizes=[(n, n) for n in sizes], append_images=[astral_icon(n) for n in sizes[:-1]])
astral_icon(256).save("assets/phial.png")
astral_icon(32).save("assets/tray.png")
lit(astral_icon(32), 1.2, 0.0).save("assets/tray-error.png")
astral_recording().save("assets/tray-recording.png")

# The Stream Deck plugin: full-colour keys, and white glyphs for its list of actions.
DECK = "assets/streamdeck/"
os.makedirs(DECK, exist_ok=True)

def both(im, name, size):
    im.resize((size, size), Image.LANCZOS).save(f"{DECK}{name}.png")
    im.resize((size * 2, size * 2), Image.LANCZOS).save(f"{DECK}{name}@2x.png")

def phial_key_bg():
    """Deep Astral midnight backdrop with soft sapphire luminescence behind the crystal phial."""
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    dx, dy = xx - 0.5, yy - 0.52
    r2 = dx * dx + dy * dy
    bloom = np.exp(-r2 / (2.0 * 0.28 * 0.28))
    bg = np.zeros((S, S, 3), dtype=np.float32)
    bg[:, :, 0] = 6.0 + bloom * 22.0
    bg[:, :, 1] = 11.0 + bloom * 52.0
    bg[:, :, 2] = 24.0 + bloom * 130.0
    im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
    bottle = lit(ASTRAL_CUTOUT.crop((170, 95, 854, 779)), 1.25, 1.1).resize((S, S), Image.LANCZOS)
    im.alpha_composite(bottle)
    return im

def astral_lens():
    """Recolors the classic red iris lens into a luminous Astral sapphire prism lens."""
    im = lit(LENS.crop((52, 90, 932, 970)), 1.9).resize((S, S), Image.LANCZOS).convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    redness = np.clip((r - np.maximum(g, b)) / 255.0, 0.0, 1.0)
    mask = np.clip((r - np.maximum(g, b)) / 32.0, 0.0, 1.0)
    # Shift red-dominant iris & inner glass reflection into vibrant Astral sapphire
    nr = r * (1.0 - mask) + (r * 0.24 + 28.0 * redness) * mask
    ng = g * (1.0 - mask) + (r * 0.58 + 56.0 * redness) * mask
    nb = b * (1.0 - mask) + np.minimum(255.0, r * 1.08 + 70.0 * redness) * mask
    arr[:, :, 0] = np.clip(nr, 0, 255)
    arr[:, :, 1] = np.clip(ng, 0, 255)
    arr[:, :, 2] = np.clip(nb, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), mode="RGBA")

def key(text):
    """The phial with how much it saves."""
    im = phial_key_bg()
    at, font = (S // 2, 735), ImageFont.truetype("segoeuib.ttf", 400)
    shade = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shade).text(at, text, font=font, fill=(0, 0, 0, 255), anchor="mm", stroke_width=36)
    im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(34)))
    ImageDraw.Draw(im).text(at, text, font=font, fill=WHITE, anchor="mm")
    return im

for name, text in (("clip10", "10s"), ("clip30", "30s"), ("clip60", "1m"), ("clip120", "2m")):
    both(key(text), name, 72)
both(astral_lens(), "screenshot", 72)

def record(on):
    """A ring on the phial, and while it records a glowing Astral sapphire key with the stop square."""
    if on:
        yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
        dx, dy = xx - 0.5, yy - 0.45
        bloom = np.exp(-(dx * dx + dy * dy) / (2.0 * 0.42 * 0.42))
        bg = np.zeros((S, S, 3), dtype=np.float32)
        bg[:, :, 0] = 14.0 + bloom * 54.0
        bg[:, :, 1] = 40.0 + bloom * 102.0
        bg[:, :, 2] = 126.0 + bloom * 129.0
        im = Image.fromarray(np.clip(bg, 0, 255).astype(np.uint8), mode="RGB").convert("RGBA")
        # Subtle glass edge rim
        rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(rim).rounded_rectangle((16, 16, S - 17, S - 17), 90, outline=(190, 222, 255, 130), width=16)
        im.alpha_composite(rim)
        shade = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ImageDraw.Draw(shade).rounded_rectangle((312, 326, 712, 726), 64, fill=(4, 10, 32, 210))
        im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(32)))
        ImageDraw.Draw(im).rounded_rectangle((322, 322, 702, 702), 60, fill=WHITE)
        return im
    im = phial_key_bg()
    shade = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shade).ellipse((292, 515, 732, 955), fill=(0, 0, 0, 235))
    im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(34)))
    d = ImageDraw.Draw(im)
    d.ellipse((322, 545, 702, 925), outline=WHITE, width=62)
    d.ellipse((430, 653, 594, 817), fill=WHITE)
    return im

both(record(False), "record", 72)
both(record(True), "recording", 72)

def bookmark(d, l, t, w, fill):
    """What marks a moment, `w` wide."""
    d.polygon([(l, t), (l + w, t), (l + w, t + w * 1.45), (l + w / 2, t + w * 1.05), (l, t + w * 1.45)], fill=fill)

def mark():
    im = phial_key_bg()
    shade = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bookmark(ImageDraw.Draw(shade), 340, 490, 344, (0, 0, 0, 255))
    im.alpha_composite(shade.filter(ImageFilter.GaussianBlur(34)))
    bookmark(ImageDraw.Draw(im), 372, 510, 280, WHITE)
    return im

both(mark(), "mark", 72)

def flag():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bookmark(ImageDraw.Draw(im), 232, 112, 560, WHITE)
    return im

both(flag(), "flag", 20)

def dot():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((152, 152, 872, 872), outline=WHITE, width=110)
    d.ellipse((372, 372, 652, 652), fill=WHITE)
    return im

def glyph():
    """Minimalist faceted phial glyph for Stream Deck action lists."""
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Stopper & collar
    d.polygon([(380, 50), (644, 50), (618, 190), (406, 190)], fill=WHITE)
    d.rounded_rectangle((350, 200, 674, 290), 30, fill=WHITE)
    # Faceted body outline
    d.polygon([(390, 300), (634, 300), (810, 440), (700, 945), (324, 945), (214, 440)], fill=WHITE)
    d.polygon([(430, 365), (594, 365), (725, 465), (635, 875), (389, 875), (299, 465)], fill=(0, 0, 0, 0))
    # High liquid fill inside
    d.polygon([(345, 510), (679, 510), (610, 835), (414, 835)], fill=WHITE)
    return im

def camera():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((372, 236, 652, 420), 60, fill=WHITE)
    d.rounded_rectangle((172, 322, 852, 802), 90, fill=WHITE)
    d.ellipse((352, 402, 672, 722), fill=(0, 0, 0, 0))
    d.ellipse((422, 472, 602, 652), fill=WHITE)
    return im

both(glyph(), "clip", 20)
both(glyph(), "category", 28)
both(camera(), "shot", 20)
both(dot(), "dot", 20)
both(astral_app, "plugin", 256)

def png_bytes(im):
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return buf.getvalue()

def literal_bytes(data):
    return 'b"' + "".join("\\x%02x" % b for b in data) + '"', len(data)

def write_icons(path, ns, items):
    with open(path, "w", newline="\n") as f:
        f.write(f"// Generated by tools/icon.py. Do not edit.\nnamespace {ns}\n\n")
        for name, im in items:
            text, n = literal_bytes(png_bytes(im))
            f.write(f"pub const {name}: [u8; {n}] = {text}\n")

write_icons("recorder/icons.blood", "recorder", [
    ("ICON", astral_icon(32)),
    ("ICON_ERROR", lit(astral_icon(32), 1.2, 0.0)),
    ("ICON_RECORDING", astral_recording()),
    ("VIAL_ICON", vial_icon(32)),
    ("VIAL_ICON_ERROR", lit(vial_icon(32), 1.2, 0.0)),
    ("VIAL_ICON_RECORDING", vial_recording()),
])

def crest(cutout, height):
    """The bottle beside the name at the top of the window, 14 by 36 points. Its glass is dark, and small
    it would be lost on the window, so its shadows are lifted more than its lights."""
    l, t, r, b = cutout.getchannel("A").point(lambda a: 255 if a > 24 else 0).getbbox()
    width = round(height * 14 / 36)
    k = min(width / (r - l), height / (b - t))
    size = (round((r - l) * k), round((b - t) * k))
    im = cutout.crop((l, t, r, b)).resize(size, Image.LANCZOS)
    red, green, blue, alpha = im.split()
    lift = lambda p: min(255, round(275 * (p / 255) ** 0.68))
    im = Image.merge("RGBA", (red.point(lift), green.point(lift), blue.point(lift), alpha))
    out = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    out.paste(im, ((width - size[0]) // 2, (height - size[1]) // 2))
    return out

write_icons("library/icons.blood", "library", [
    ("WIN_BIG", astral_icon(64)),
    ("WIN_SMALL", astral_icon(32)),
    ("VIAL_WIN_BIG", vial_icon(64)),
    ("VIAL_WIN_SMALL", vial_icon(32)),
    *((f"CREST_{h}", crest(ASTRAL_CUTOUT, h)) for h in (36, 54, 72)),
    *((f"VIAL_CREST_{h}", crest(CUTOUT, h)) for h in (36, 54, 72)),
])
