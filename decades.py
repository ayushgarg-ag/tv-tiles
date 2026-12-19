"""Era-styled decade tiles. Each returns a finished 600x600 tile with its own title treatment."""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from cool_tiles import gradient, glow_blobs, screen, over, rgb, img, arr, tex_stars, tex_grid, vignette, grain, dec80, mkfont, OSWALD, BEBAS

S = 600
def font(size, path=OSWALD): return mkfont(path, size)

def centered(d, text, f, cy, W=S):
    bb = d.textbbox((0, 0), text, font=f)
    return ((W - (bb[2] - bb[0])) / 2 - bb[0], cy - (bb[3] - bb[1]) / 2 - bb[1])

def text_mask(text, f, cy, dx=0, dy=0):
    m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m); x, y = centered(d, text, f, cy)
    d.text((x + dx, y + dy), text, font=f, fill=255); return m

def glow_text(im, text, f, cy, core, glow, spread=(28, 12, 4), strength=(1, .9, .8)):
    m = text_mask(text, f, cy)
    for r, s in zip(spread, strength): im = over(im, rgb(glow), m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * s * 1.6))))
    return over(im, rgb(core), m)

def shadow(im, m, r=10, a=.85, dy=6):
    sh = Image.new('L', (S, S), 0); sh.paste(m, (0, dy)); return over(im, (0, 0, 0), sh.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * a)))

# ---- 1970s: disco ball and light beams ----
def d1970s():
    im = gradient(S, S, '#2b0a3d', '#120318', 90)
    im = screen(im, glow_blobs(S, S, [(S * .5, S * 1.05, S * .55, '#c2410c'), (S * .5, S * .2, S * .3, '#7e22ce')], 70))
    cx, cy, R = S * .5, S * .15, S * .13
    beams = Image.new('L', (S, S), 0); bd = ImageDraw.Draw(beams); rnd = random.Random(70)
    for i in range(14):
        a = math.radians(20 + i * 10.5 + rnd.uniform(-3, 3)); w = math.radians(1.6)
        bd.polygon([(cx, cy), (cx + 900 * math.cos(a - w), cy + 900 * math.sin(a - w)), (cx + 900 * math.cos(a + w), cy + 900 * math.sin(a + w))], fill=70)
    im = over(im, (255, 214, 140), beams.filter(ImageFilter.GaussianBlur(5)))
    ball = Image.new('RGB', (S, S), 0); bm = Image.new('L', (S, S), 0); ImageDraw.Draw(bm).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    d = ImageDraw.Draw(ball); n = 14
    for i in range(n):
        for j in range(n):
            x0, y0 = cx - R + i * 2 * R / n, cy - R + j * 2 * R / n
            u, v = (x0 - cx) / R, (y0 - cy) / R
            lit = max(0, 1 - math.hypot(u + .35, v + .4)) * 200 + rnd.uniform(20, 80)
            if rnd.random() < .06: lit = 255
            c = (int(min(255, lit * 1.0)), int(min(255, lit * .92)), int(min(255, lit * 1.05)))
            d.rectangle([x0 + 1, y0 + 1, x0 + 2 * R / n - 1, y0 + 2 * R / n - 1], fill=c)
    im.paste(ball, (0, 0), bm)
    ImageDraw.Draw(im).line([(cx, 0), (cx, cy - R)], fill=(180, 180, 190), width=3)
    sp = Image.new('L', (S, S), 0); sd = ImageDraw.Draw(sp)
    for _ in range(26):
        x, y, r = rnd.uniform(0, S), rnd.uniform(S * .35, S), rnd.uniform(3, 9); sd.ellipse([x - r, y - r, x + r, y + r], fill=200)
    im = over(im, (255, 236, 200), sp.filter(ImageFilter.GaussianBlur(2)))
    f = font(150); m = text_mask('1970s', f, S * .5)
    im = shadow(im, m)
    fill = gradient(S, S, '#fde047', '#f97316', 90)
    im.paste(fill, (0, 0), m)
    return grain(vignette(im, .4), 6)

# ---- 1980s: keep the synthwave look, neon title ----
def d1980s():
    im = dec80(S, S)
    f = font(150); m = text_mask('1980s', f, S * .5)
    im = shadow(im, m, 14, .9)
    im = glow_text(im, '1980s', f, S * .5, '#fff1fb', '#ff2bd6', (30, 12, 4))
    return im

# ---- 1990s: VHS tape playback ----
def d1990s():
    im = gradient(S, S, '#0b1a5e', '#050a2a', 90)
    rng = np.random.default_rng(90); a = arr(im)
    a += rng.normal(0, 10, (S, S, 1))
    for y in range(0, S, 3): a[y] *= .78
    for _ in range(5):
        y = int(rng.uniform(0, S)); h = int(rng.uniform(2, 7)); a[y:y + h] = np.roll(a[y:y + h], int(rng.uniform(-30, 30)), axis=1) + 25
    im = img(a)
    f = font(150)
    for col, dx in (('#ff0040', -7), ('#00e5ff', 7)):
        im = screen(im, Image.merge('RGB', [m.point(lambda v, c=c: v * c // 255) for m, c in zip([text_mask('1990s', f, S * .5, dx)] * 3, rgb(col))]))
    im = over(im, (245, 245, 245), text_mask('1990s', f, S * .5))
    hud = font(46, BEBAS); d = ImageDraw.Draw(im)
    d.text((44, 40), 'PLAY', font=hud, fill=(235, 235, 235)); d.polygon([(130, 46), (130, 82), (160, 64)], fill=(235, 235, 235))
    d.text((44, S - 92), 'SP  0:19:90', font=hud, fill=(235, 235, 235))
    tr = Image.new('L', (S, S), 0); ImageDraw.Draw(tr).rectangle([0, S * .86, S, S * .9], fill=60)
    im = over(im, (255, 255, 255), tr.filter(ImageFilter.GaussianBlur(3)))
    return vignette(im, .55)

# ---- 2000s: Y2K chrome ----
def d2000s():
    im = gradient(S, S, '#020617', '#172554', 90)
    im = screen(im, glow_blobs(S, S, [(S * .5, S * .5, S * .38, '#1d4ed8'), (S * .8, S * .2, S * .15, '#a5b4fc')], 60))
    d = ImageDraw.Draw(im)
    for k, (rx, ry, rot) in enumerate(((.46, .14, -12), (.42, .11, 14))):
        ring = Image.new('L', (S, S), 0); ImageDraw.Draw(ring).ellipse([S * (.5 - rx), S * (.5 - ry), S * (.5 + rx), S * (.5 + ry)], outline=200, width=3)
        im = over(im, (165, 200, 255), ring.rotate(rot, resample=Image.BICUBIC))
    rnd = random.Random(2000); sp = Image.new('RGB', (S, S), 0); sd = ImageDraw.Draw(sp)
    for _ in range(14):
        x, y, r = rnd.uniform(0, S), rnd.uniform(0, S), rnd.uniform(8, 26)
        sd.polygon([(x, y - r), (x + r * .15, y - r * .15), (x + r, y), (x + r * .15, y + r * .15), (x, y + r), (x - r * .15, y + r * .15), (x - r, y), (x - r * .15, y - r * .15)], fill=(220, 230, 255))
    im = screen(im, sp)
    f = font(150); m = text_mask('2000s', f, S * .5)
    im = shadow(im, m, 12, .9, 8)
    ol = m.filter(ImageFilter.MaxFilter(7)); im = over(im, (30, 41, 80), ol)
    yy = np.linspace(0, 1, S)[:, None]
    band = np.interp(yy, [0, .40, .5, .52, .62, 1], [255, 210, 120, 70, 200, 240])
    chrome = img(np.repeat(np.repeat(band, S, 1)[..., None], 3, 2) * np.array([.95, .97, 1.0]))
    im.paste(chrome, (0, 0), m)
    im = over(im, (255, 255, 255), m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v // 4))
    return vignette(im, .35)

# ---- 2010s: neon sign on a brick wall ----
def d2010s():
    im = Image.new('RGB', (S, S), (58, 30, 26)); d = ImageDraw.Draw(im); rnd = random.Random(2010)
    bh, bw = 34, 92
    for r in range(0, S // bh + 1):
        off = (bw // 2) * (r % 2)
        for c in range(-1, S // bw + 2):
            x, y = c * bw - off, r * bh; t = rnd.randint(-14, 14)
            d.rectangle([x + 3, y + 3, x + bw - 3, y + bh - 3], fill=(88 + t, 44 + t // 2, 36 + t // 2))
    im = img(arr(im) * .42)
    im = grain(im, 7)
    f = font(150)
    m = text_mask('2010s', f, S * .5)
    tube = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5))
    im = over(im, (255, 60, 180), m.filter(ImageFilter.GaussianBlur(40)).point(lambda v: min(255, int(v * 1.2))))
    im = over(im, (255, 80, 200), tube.filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, int(v * 2))))
    im = over(im, (255, 120, 215), tube.filter(ImageFilter.GaussianBlur(3)))
    im = over(im, (255, 235, 250), tube.filter(ImageFilter.MinFilter(3)))
    return vignette(im, .5)

# ---- 2020s: aurora + frosted glass, centred ----
def d2020s():
    im = gradient(S, S, '#020617', '#0f172a', 90)
    im = screen(im, glow_blobs(S, S, [(S * .2, S * .3, S * .35, '#22c55e'), (S * .62, S * .18, S * .3, '#06b6d4'), (S * .85, S * .62, S * .3, '#8b5cf6'), (S * .3, S * .85, S * .25, '#ec4899')], S * .12))
    im = tex_stars(im, 20, 90)
    box = (S * .1, S * .32, S * .9, S * .68)
    blur = im.filter(ImageFilter.GaussianBlur(18)); m = Image.new('L', (S, S), 0); ImageDraw.Draw(m).rounded_rectangle(box, 32, fill=255)
    im.paste(blur, (0, 0), m); im = over(im, (255, 255, 255), m.point(lambda v: v // 6))
    ImageDraw.Draw(im).rounded_rectangle(box, 32, outline=(255, 255, 255), width=2)
    f = font(150); cy = S * .5
    tm = text_mask('2020s', f, cy)
    im = shadow(im, tm, 10, .5, 4)
    im.paste(gradient(S, S, '#a7f3d0', '#e9d5ff', 0), (0, 0), tm)
    return im

TILES = {'1970s': d1970s, '1980s': d1980s, '1990s': d1990s, '2000s': d2000s, '2010s': d2010s, '2020s': d2020s}

if __name__ == '__main__':
    import sys, os
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    ims = []
    for k in ['2020s', '2010s', '2000s', '1990s', '1980s', '1970s']:
        im = TILES[k](); im.save(f'{out}/{k}.jpg', quality=90); ims.append(im)
    sheet = Image.new('RGB', (3 * 410, 2 * 410), (20, 20, 24))
    for i, im in enumerate(ims): sheet.paste(im.resize((400, 400)), ((i % 3) * 410 + 5, (i // 3) * 410 + 5))
    sheet.save('Decade tiles.jpg', quality=90)
