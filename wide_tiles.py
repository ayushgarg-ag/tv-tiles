"""Landscape (16:9) Nuvio folder tiles, plus text-free hero backdrops and transparent title logos.

Trial: Decades + Themes. Writes new files next to the square ones (nothing is overwritten):
  decades-wide/<name>.jpg, themes-wide/<name>.jpg   960x540 tiles (name baked in)
  hero/<name>.jpg                                    1920x1080 hero backdrop, no text
  logo/<name>.png                                    880x400 transparent title logo
Run:  python3 wide_tiles.py <out_dir>
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import cool_tiles as ct
from cool_tiles import gradient, glow_blobs, screen, over, rgb, img, arr, tex_stars, tex_grid, vignette, grain, apply, icon, BEBAS, OSWALD

W, H = 960, 540


def mkfont(path, size):
    f = ImageFont.truetype(path, size)
    try:
        if 'Oswald' in path: f.set_variation_by_axes([650])
    except Exception:
        pass  # static Oswald build
    return f
ct.mkfont = mkfont


# ---------------- shared text helpers ----------------
def tmask(size, text, f, cx, cy, anchor='mm'):
    m = Image.new('L', size, 0); ImageDraw.Draw(m).text((cx, cy), text, font=f, fill=255, anchor=anchor); return m

def drop(im, m, r=10, a=.85, dy=6):
    sh = Image.new('L', im.size, 0); sh.paste(m, (0, dy)); return over(im, (0, 0, 0), sh.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * a)))

def glow(im, m, core, col, spread=(30, 12, 4)):
    for r in spread: im = over(im, rgb(col), m.filter(ImageFilter.GaussianBlur(r)).point(lambda v: min(255, int(v * 1.5))))
    return over(im, rgb(core), m)

def frame(im, a=45):
    m = Image.new('L', im.size, 0); k = int(im.size[1] * .04)
    ImageDraw.Draw(m).rounded_rectangle([k, k, im.size[0] - k, im.size[1] - k], 10, outline=a, width=2)
    return over(im, (255, 255, 255), m)


# ---------------- decade art at any size ----------------
def a1970s(w, h, ball=True, by=.19):
    im = gradient(w, h, '#2b0a3d', '#120318', 90)
    im = screen(im, glow_blobs(w, h, [(w * .5, h * 1.05, w * .4, '#c2410c'), (w * .5, h * .2, w * .22, '#7e22ce')], h * .12))
    cx, cy, R = w * (.5 if by == .19 else .62), h * by, h * .13
    beams = Image.new('L', (w, h), 0); bd = ImageDraw.Draw(beams); rnd = random.Random(70)
    for i in range(16):
        a = math.radians(8 + i * 10.8 + rnd.uniform(-3, 3)); dw = math.radians(1.4)
        bd.polygon([(cx, cy), (cx + 3 * w * math.cos(a - dw), cy + 3 * w * math.sin(a - dw)), (cx + 3 * w * math.cos(a + dw), cy + 3 * w * math.sin(a + dw))], fill=70)
    im = over(im, (255, 214, 140), beams.filter(ImageFilter.GaussianBlur(5)))
    if ball:
        bl = Image.new('RGB', (w, h), 0); bm = Image.new('L', (w, h), 0); ImageDraw.Draw(bm).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
        d = ImageDraw.Draw(bl); n = 14
        for i in range(n):
            for j in range(n):
                x0, y0 = cx - R + i * 2 * R / n, cy - R + j * 2 * R / n
                u, v = (x0 - cx) / R, (y0 - cy) / R
                lit = max(0, 1 - math.hypot(u + .35, v + .4)) * 200 + rnd.uniform(20, 80)
                if rnd.random() < .06: lit = 255
                d.rectangle([x0 + 1, y0 + 1, x0 + 2 * R / n - 1, y0 + 2 * R / n - 1], fill=(int(min(255, lit)), int(min(255, lit * .92)), int(min(255, lit * 1.05))))
        im.paste(bl, (0, 0), bm)
        ImageDraw.Draw(im).line([(cx, 0), (cx, cy - R)], fill=(180, 180, 190), width=3)
    sp = Image.new('L', (w, h), 0); sd = ImageDraw.Draw(sp)
    for _ in range(int(40 * w / 960)):
        x, y, r = rnd.uniform(0, w), rnd.uniform(h * .35, h), rnd.uniform(3, 8); sd.ellipse([x - r, y - r, x + r, y + r], fill=200)
    return over(im, (255, 236, 200), sp.filter(ImageFilter.GaussianBlur(2)))

def a1980s(w, h, sun_x=.5, hz=.62):
    im = gradient(w, h, '#14022e', '#4a0a52', 90); hzy = int(h * hz); R = h * .32
    sun = Image.new('L', (w, h), 0); sd = ImageDraw.Draw(sun); sd.ellipse([w * sun_x - R, hzy - 2 * R, w * sun_x + R, hzy], fill=255)
    y, g = hzy - R * .9, 3
    while y < hzy: sd.rectangle([0, y, w, y + g], fill=0); y += h * .027; g += 1.3
    im = screen(im, glow_blobs(w, h, [(w * sun_x, hzy - R, R * 1.3, '#9d174d')], R * .5))
    im.paste(gradient(w, h, '#ffd166', '#ff2e88', 90), (0, 0), sun)
    ImageDraw.Draw(im).rectangle([0, hzy, w, h], fill=(10, 1, 22))
    lay = Image.new('RGB', (w, h), 0); d = ImageDraw.Draw(lay); c = rgb('#ff2bd6')
    for i in range(-40, 41): d.line([(w * sun_x + i * w * .012, hzy), (w * sun_x + i * w * .09, h)], fill=c, width=max(2, w // 480))
    yy, s = hzy, h * .008
    while yy < h: d.line([(0, yy), (w, yy)], fill=c, width=max(2, w // 480)); s *= 1.32; yy += s
    lay = Image.composite(lay, Image.new('RGB', (w, h), 0), Image.linear_gradient('L').resize((w, h)))
    im = screen(im, lay)
    return tex_stars(im, 3, int(160 * w / 960))

def a1990s(w, h):
    im = gradient(w, h, '#0b1a5e', '#050a2a', 90)
    rng = np.random.default_rng(90); a = arr(im); a += rng.normal(0, 10, (h, w, 1))
    for y in range(0, h, 3): a[y] *= .78
    for _ in range(5):
        y = int(rng.uniform(0, h)); hh = int(rng.uniform(2, 7)); a[y:y + hh] = np.roll(a[y:y + hh], int(rng.uniform(-30, 30)), axis=1) + 25
    return img(a)

def a2000s(w, h):
    im = gradient(w, h, '#020617', '#172554', 90)
    im = screen(im, glow_blobs(w, h, [(w * .5, h * .5, h * .4, '#1d4ed8'), (w * .82, h * .2, h * .16, '#a5b4fc')], h * .1))
    for rx, ry, rot in ((.44, .2, -8), (.4, .16, 9)):
        ring = Image.new('L', (w, h), 0); ImageDraw.Draw(ring).ellipse([w * (.5 - rx), h * (.5 - ry), w * (.5 + rx), h * (.5 + ry)], outline=200, width=3)
        im = over(im, (165, 200, 255), ring.rotate(rot, resample=Image.BICUBIC))
    rnd = random.Random(2000); sp = Image.new('RGB', (w, h), 0); sd = ImageDraw.Draw(sp)
    for _ in range(18):
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(8, 24)
        sd.polygon([(x, y - r), (x + r * .15, y - r * .15), (x + r, y), (x + r * .15, y + r * .15), (x, y + r), (x - r * .15, y + r * .15), (x - r, y), (x - r * .15, y - r * .15)], fill=(220, 230, 255))
    return screen(im, sp)

def a2010s(w, h):
    im = Image.new('RGB', (w, h), (58, 30, 26)); d = ImageDraw.Draw(im); rnd = random.Random(2010); bh, bw = 34, 92
    for r in range(0, h // bh + 1):
        off = (bw // 2) * (r % 2)
        for c in range(-1, w // bw + 2):
            x, y = c * bw - off, r * bh; t = rnd.randint(-14, 14)
            d.rectangle([x + 3, y + 3, x + bw - 3, y + bh - 3], fill=(88 + t, 44 + t // 2, 36 + t // 2))
    return grain(img(arr(im) * .42), 7)

def a2020s(w, h):
    im = gradient(w, h, '#020617', '#0f172a', 90)
    im = screen(im, glow_blobs(w, h, [(w * .18, h * .3, h * .4, '#22c55e'), (w * .5, h * .15, h * .35, '#06b6d4'), (w * .85, h * .6, h * .4, '#8b5cf6'), (w * .35, h * .9, h * .3, '#ec4899')], h * .14))
    return tex_stars(im, 20, 120)


# ---------------- decade wide tiles (title styled per era) ----------------
def decade_tile(k):
    f = mkfont(OSWALD, 250); cx, cy = W * .5, H * .5
    m = tmask((W, H), k, f, cx, cy)
    if k == '1970s':
        im = a1970s(W, H); im = drop(im, m); im.paste(gradient(W, H, '#fde047', '#f97316', 90), (0, 0), m); im = grain(vignette(im, .4), 6)
    elif k == '1980s':
        im = a1980s(W, H); im = drop(im, m, 14, .9); im = glow(im, m, '#fff1fb', '#ff2bd6')
    elif k == '1990s':
        im = a1990s(W, H)
        for col, dx in (('#ff0040', -8), ('#00e5ff', 8)):
            mm = tmask((W, H), k, f, cx + dx, cy); im = screen(im, Image.merge('RGB', [mm.point(lambda v, c=c: v * c // 255) for c in rgb(col)]))
        im = over(im, (245, 245, 245), m)
        hud = mkfont(BEBAS, 48); d = ImageDraw.Draw(im)
        d.text((44, 34), 'PLAY', font=hud, fill=(235, 235, 235)); d.polygon([(132, 40), (132, 76), (162, 58)], fill=(235, 235, 235))
        d.text((W - 44, H - 34), 'SP  0:19:90', font=hud, fill=(235, 235, 235), anchor='rd')
        im = vignette(im, .55)
    elif k == '2000s':
        im = a2000s(W, H); im = drop(im, m, 12, .9, 8); im = over(im, (30, 41, 80), m.filter(ImageFilter.MaxFilter(7)))
        yy = np.linspace(0, 1, H)[:, None]; band = np.interp(yy, [0, .36, .5, .52, .66, 1], [255, 210, 120, 70, 200, 240])
        im.paste(img(np.repeat(np.repeat(band, W, 1)[..., None], 3, 2) * np.array([.95, .97, 1.0])), (0, 0), m)
        im = vignette(over(im, (255, 255, 255), m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v // 4)), .35)
    elif k == '2010s':
        im = a2010s(W, H); tube = m.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.MaxFilter(5))
        im = over(im, (255, 60, 180), m.filter(ImageFilter.GaussianBlur(40)).point(lambda v: min(255, int(v * 1.2))))
        im = over(im, (255, 80, 200), tube.filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, int(v * 2))))
        im = over(im, (255, 120, 215), tube.filter(ImageFilter.GaussianBlur(3)))
        im = vignette(over(im, (255, 235, 250), tube.filter(ImageFilter.MinFilter(3))), .5)
    else:  # 2020s
        im = a2020s(W, H); box = (W * .17, H * .2, W * .83, H * .8)
        bm = Image.new('L', (W, H), 0); ImageDraw.Draw(bm).rounded_rectangle(box, 36, fill=255)
        im.paste(im.filter(ImageFilter.GaussianBlur(18)), (0, 0), bm); im = over(im, (255, 255, 255), bm.point(lambda v: v // 6))
        ImageDraw.Draw(im).rounded_rectangle(box, 36, outline=(255, 255, 255), width=2)
        im = drop(im, m, 10, .5, 4); im.paste(gradient(W, H, '#a7f3d0', '#e9d5ff', 0), (0, 0), m)
    return grain(frame(im), 3)


# ---------------- theme wide tiles: art + icon on the right, title on the left ----------------
def fit_lines(text, maxw, size):
    words = text.split(); best = None
    for i in range(0, len(words)):
        lines = [' '.join(words)] if i == 0 else [' '.join(words[:i]), ' '.join(words[i:])]
        f = mkfont(BEBAS, size); w = max(f.getlength(l) for l in lines); s = min(size, int(size * maxw / w))
        sc = (s, -len(lines))
        if best is None or sc > best[0]: best = (sc, lines, s)
    return best[1], best[2]

def theme_tile(name):
    c1, c2, tex, ic, icol, kw = ct.D[name]
    im = gradient(W, H, c1, c2)
    for t in tex: im = apply(im, t)
    kw = dict(kw); kw.pop('pos', None); kw.pop('size', None); rot = kw.pop('rot', -12)
    im = ct.hero(im, ic, icol, size=.62, pos=(.76, .52), rot=rot, **kw)  # size is a fraction of W -> ~600px icon
    im = vignette(im, .4)
    # left scrim so the title reads on busy art
    sm = Image.new('L', (W, H), 0); ImageDraw.Draw(sm).rectangle([0, 0, W * .62, H], fill=150)
    im = over(im, (0, 0, 0), sm.filter(ImageFilter.GaussianBlur(90)))
    s = 140; f = mkfont(BEBAS, s); t = name.upper()  # one size for every theme tile
    lines = [t] if f.getlength(t) <= W * .6 else fit_lines(t, W * .6, s)[0]; lh = s * .92; y0 = H / 2 - lh * len(lines) / 2
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for i, l in enumerate(lines): d.text((W * .07, y0 + i * lh), l, font=f, fill=255, anchor='lt')
    im = drop(im, m, s * .09, .9, 4)
    im = over(im, (255, 255, 255), m)
    return grain(frame(im), 3)


# ---------------- hero backdrops (no text) ----------------
HW, HH = 1920, 1080
def hero_space():
    im = gradient(HW, HH, '#020617', '#0b1033', 90)
    im = tex_stars(im, 12, 1800, ('#6d28d9', '#0369a1'))
    # a big lit ringed planet, upper-middle-right (the hero box crops top/bottom and fades on the left)
    cx, cy, R = HW * .62, HH * .44, HH * .25; tilt = math.radians(-14)
    im = screen(im, glow_blobs(HW, HH, [(cx, cy, R * 1.2, '#9a3412')], R * .4))
    yy, xx = np.mgrid[0:HH, 0:HW].astype(np.float32)
    u, v = (xx - cx) / R, (yy - cy) / R; rr = u * u + v * v; inside = rr <= 1
    z = np.sqrt(np.clip(1 - rr, 0, 1))
    lx, ly, lz = -.55, -.45, .7; n = math.sqrt(lx * lx + ly * ly + lz * lz)
    light = np.clip((u * lx + v * ly + z * lz) / n, 0, 1) ** .9 * .95 + .05
    # banded colour, bands follow the tilt
    vb = -u * math.sin(tilt) + v * math.cos(tilt)
    t = (np.sin(vb * 9.0) * .5 + .5) * .6 + (np.sin(vb * 23 + 1) * .5 + .5) * .4
    c1, c2 = np.array(rgb('#fed7aa'), np.float32), np.array(rgb('#c2410c'), np.float32)
    col = (c1 * (1 - t[..., None]) + c2 * t[..., None]) * light[..., None]
    a = arr(im); a[inside] = col[inside]
    # ring: ellipse in the tilted frame; the front half is drawn over the planet
    ru = u * math.cos(tilt) + v * math.sin(tilt); rv = -u * math.sin(tilt) + v * math.cos(tilt)
    e = np.sqrt((ru / 1.9) ** 2 + (rv / .42) ** 2)
    ring = np.clip(1 - np.abs(e - 1) / .045, 0, 1) * .9 + np.clip(1 - np.abs(e - .9) / .02, 0, 1) * .5
    ring = np.clip(ring, 0, 1)
    show = np.where(inside & (rv < 0), 0, ring)  # back half hidden behind the planet
    shade = np.where(rv > 0, 1, .85)
    rc = np.array(rgb('#fde6be'), np.float32)
    a = a * (1 - show[..., None]) + rc * shade[..., None] * show[..., None]
    im = img(a)
    return grain(vignette(im, .35), 3)

def hero_1980s():
    return grain(a1980s(HW, HH, sun_x=.6, hz=.66), 3)


# ---------------- title logo (transparent) ----------------
def logo_1980s():
    LW, LH = 880, 400; pad = 30
    f = mkfont(OSWALD, 300); m = tmask((LW, LH), '1980s', f, LW / 2, LH / 2)
    bb = m.getbbox(); s = min((LW - 2 * pad) / (bb[2] - bb[0]), (LH - 2 * pad) / (bb[3] - bb[1]))
    f = mkfont(OSWALD, int(300 * s)); m = tmask((LW, LH), '1980s', f, LW / 2, LH / 2)
    rgba = Image.new('RGBA', (LW, LH), (0, 0, 0, 0))
    a = np.zeros((LH, LW), np.float32); col = np.zeros((LH, LW, 3), np.float32)
    def add(mask, c, k=1.0):
        ma = arr(mask) / 255 * k; ma = np.clip(ma, 0, 1)
        col[:] = col * (1 - ma[..., None]) + np.array(rgb(c)) * ma[..., None]; a[:] = a + ma * (1 - a)
    for r in (24, 10, 4): add(m.filter(ImageFilter.GaussianBlur(r)), '#ff2bd6', 1.3)
    add(m, '#fff1fb')
    out = np.dstack([col, a * 255]); return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), 'RGBA')


THEMES = ['Christmas', 'Musicals', 'Sports Movies', 'Space', 'Heists', 'Superheroes', 'Spies', 'Courtroom', 'Coming of Age', 'Dystopia', 'Presidents']
DECADES = ['2020s', '2010s', '2000s', '1990s', '1980s', '1970s']

if __name__ == '__main__':
    out = sys.argv[1]
    for sub in ('decades-wide', 'themes-wide', 'hero', 'logo'): os.makedirs(f'{out}/{sub}', exist_ok=True)
    only = sys.argv[2] if len(sys.argv) > 2 else None
    for k in DECADES:
        if not only or only in ('decades', k): decade_tile(k).save(f'{out}/decades-wide/{k}.jpg', quality=88)
    for n in THEMES:
        if not only or only in ('themes', n): theme_tile(n).save(f'{out}/themes-wide/{ct.slug(n)}.jpg', quality=88)
    if not only or only == 'extras':
        hero_space().save(f'{out}/hero/space.jpg', quality=86)
        hero_1980s().save(f'{out}/hero/1980s.jpg', quality=86)
        logo_1980s().save(f'{out}/logo/1980s.png')
