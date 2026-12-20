"""Themed Nuvio folder tiles: gradient + texture + large glowing icon + fixed-size title per folder."""
import io, json, math, os, random, re, sys
import numpy as np
import cairosvg
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

SRC, OUT = (sys.argv + [None, None, None])[1:3] if __name__ == "__main__" else (None, None)
FONTS = '/home/claude/fonts/'
BEBAS = FONTS + 'BebasNeue-Regular.ttf'
OSWALD = FONTS + 'Oswald[wght].ttf'
ICONS = '/home/claude/tiles/icons/package/icons/'
S = 600  # square tile


def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def arr(im): return np.asarray(im, np.float32)
def img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def screen(base, layer):  # additive-ish blend
    a, b = arr(base), arr(layer)
    return img(255 - (255 - a) * (255 - b) / 255)
def over(base, color, alpha_l):  # paint a colour through an L mask
    lay = Image.new('RGB', base.size, color); base = base.copy(); base.paste(lay, (0, 0), alpha_l); return base

# ---------------- base + textures ----------------
def gradient(W, H, c1, c2, angle=35):
    t = math.radians(angle)
    yy, xx = np.mgrid[0:H, 0:W]
    k = ((xx / W - .5) * math.cos(t) + (yy / H - .5) * math.sin(t)) + .5
    k = np.clip(k, 0, 1)[..., None]
    return img(np.array(rgb(c1), np.float32) * (1 - k) + np.array(rgb(c2), np.float32) * k)

def glow_blobs(W, H, items, blur):
    lay = Image.new('RGB', (W, H), 0); d = ImageDraw.Draw(lay)
    for x, y, r, c in items: d.ellipse([x - r, y - r, x + r, y + r], fill=rgb(c))
    return lay.filter(ImageFilter.GaussianBlur(blur))

def tex_stars(im, seed=1, n=500, nebula=None):
    W, H = im.size
    if nebula: im = screen(im, glow_blobs(W, H, [(W * .2, H * .25, W * .3, nebula[0]), (W * .85, H * .8, W * .32, nebula[1])], W * .13))
    rnd = random.Random(seed); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rnd.random() * W, rnd.random() * H; r = rnd.random() ** 4 * 2.6 + .5; v = rnd.randint(110, 255)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(v, v, min(255, v + 20)))
    return im

def tex_grid(im, col, persp=True):
    W, H = im.size; lay = Image.new('RGB', im.size, 0); d = ImageDraw.Draw(lay); c = rgb(col)
    if persp:
        hz = H * .55
        for i in range(-14, 15): d.line([(W / 2 + i * 14, hz), (W / 2 + i * W * .2, H)], fill=c, width=2)
        y, s = hz, 5
        while y < H: d.line([(0, y), (W, y)], fill=c, width=2); s *= 1.32; y += s
        lay = Image.composite(lay, Image.new('RGB', im.size, 0), Image.linear_gradient('L').resize(im.size))
    else:
        for x in range(0, W, 40): d.line([(x, 0), (x, H)], fill=c, width=1)
        for y in range(0, H, 40): d.line([(0, y), (W, y)], fill=c, width=1)
    return screen(im, lay)

def tex_bokeh(im, cols, seed=2, n=26, blur=5):
    W, H = im.size; rnd = random.Random(seed)
    return screen(im, glow_blobs(W, H, [(rnd.random() * W, rnd.random() * H, rnd.uniform(.03, .1) * W, rnd.choice(cols)) for _ in range(n)], blur))

def tex_snow(im, seed=3):
    W, H = im.size; rnd = random.Random(seed); d = ImageDraw.Draw(im)
    for _ in range(220):
        x, y = rnd.random() * W, rnd.random() * H; r = rnd.random() ** 2 * 4 + .8
        d.ellipse([x - r, y - r, x + r, y + r], fill=(235, 240, 255))
    return im

def tex_rays(im, col, cx=.5, cy=1.1, n=18, alpha=50):
    W, H = im.size; m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    for i in range(n):
        a0 = math.pi * 2 * i / n; a1 = a0 + math.pi / n
        d.polygon([(cx * W, cy * H), (cx * W + 2 * W * math.cos(a0), cy * H + 2 * W * math.sin(a0)),
                   (cx * W + 2 * W * math.cos(a1), cy * H + 2 * W * math.sin(a1))], fill=alpha)
    return over(im, rgb(col), m.filter(ImageFilter.GaussianBlur(3)))

def tex_spotlight(im, col='#fff4d6'):
    W, H = im.size; m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    d.polygon([(W * .44, -10), (W * .56, -10), (W * .95, H), (W * .05, H)], fill=70)
    d.ellipse([W * .1, H * .82, W * .9, H * 1.05], fill=90)
    return over(im, rgb(col), m.filter(ImageFilter.GaussianBlur(30)))

def tex_halftone(im, col, step=22, alpha=60, corner=(1, 1)):
    W, H = im.size; m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    for y in range(0, H + step, step):
        for x in range(0, W + step, step):
            k = 1 - math.hypot((x / W) - corner[0], (y / H) - corner[1]) / 1.2
            r = max(0, k) * step * .45
            if r > .6: d.ellipse([x - r, y - r, x + r, y + r], fill=alpha)
    return over(im, rgb(col), m)

def tex_scanlines(im, alpha=40, glitch=None, seed=4):
    W, H = im.size; m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m)
    for y in range(0, H, 4): d.line([(0, y), (W, y)], fill=alpha)
    im = over(im, (0, 0, 0), m)
    if glitch:
        rnd = random.Random(seed); d = ImageDraw.Draw(im)
        for _ in range(9):
            y = rnd.random() * H; h = rnd.uniform(2, 9); x = rnd.random() * W * .6
            d.rectangle([x, y, x + rnd.uniform(.15, .45) * W, y + h], fill=rgb(rnd.choice(glitch)))
    return im

def tex_fog(im, col, seed=5, alpha=.45):
    W, H = im.size; rng = np.random.default_rng(seed)
    n = np.zeros((H, W), np.float32)
    for s, wgt in ((6, .5), (14, .3), (32, .2)):
        small = rng.random((s, s)).astype(np.float32)
        n += np.asarray(Image.fromarray((small * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255 * wgt
    m = img((n - n.min()) / (n.max() - n.min()) * 255 * alpha).convert('L')
    return over(im, rgb(col), m)

def tex_confetti(im, cols, seed=6, n=70):
    W, H = im.size; rnd = random.Random(seed); d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rnd.random() * W, rnd.random() * H; w, h = rnd.uniform(5, 14), rnd.uniform(3, 6); a = rnd.random() * math.pi
        pts = [(x + dx * math.cos(a) - dy * math.sin(a), y + dx * math.sin(a) + dy * math.cos(a)) for dx, dy in ((-w, -h), (w, -h), (w, h), (-w, h))]
        d.polygon(pts, fill=rgb(rnd.choice(cols)))
    return im

def tex_filmstrip(im, alpha=150):
    W, H = im.size; d = ImageDraw.Draw(im)
    for x0 in (0, W - 46):
        d.rectangle([x0, 0, x0 + 46, H], fill=(8, 8, 10))
        for y in range(10, H, 38): d.rounded_rectangle([x0 + 13, y, x0 + 33, y + 22], 4, fill=(60, 60, 66))
    return im

def tex_topo(im, col, seed=7, alpha=55):
    W, H = im.size; m = Image.new('L', im.size, 0); d = ImageDraw.Draw(m); rnd = random.Random(seed)
    cx, cy = W * .7, H * .35
    for i in range(1, 18):
        r = i * 26; pts = []
        for t in range(0, 361, 8):
            a = math.radians(t); rr = r * (1 + .12 * math.sin(3 * a + i) + .06 * math.cos(5 * a))
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a) * .8))
        d.line(pts, fill=alpha, width=2)
    return over(im, rgb(col), m)

def tex_chart(im, col):
    W, H = im.size; lay = Image.new('RGB', im.size, 0); d = ImageDraw.Draw(lay); rnd = random.Random(8)
    for i in range(14):
        x = 30 + i * 40; h = 60 + i * 22 + rnd.uniform(-30, 30)
        d.rectangle([x, H - h, x + 24, H], fill=tuple(v // 3 for v in rgb(col)))
    pts = [(30 + i * 40 + 12, H - (90 + i * 24 + rnd.uniform(-25, 25))) for i in range(14)]
    d.line(pts, fill=rgb(col), width=4)
    return screen(im, lay)

def tex_sparkles(im, col, seed=9, n=22):
    W, H = im.size; rnd = random.Random(seed); lay = Image.new('RGB', im.size, 0); d = ImageDraw.Draw(lay)
    for _ in range(n):
        x, y, r = rnd.random() * W, rnd.random() * H, rnd.uniform(6, 20)
        d.polygon([(x, y - r), (x + r * .22, y - r * .22), (x + r, y), (x + r * .22, y + r * .22), (x, y + r), (x - r * .22, y + r * .22), (x - r, y), (x - r * .22, y - r * .22)], fill=rgb(col))
    return screen(im, lay.filter(ImageFilter.GaussianBlur(.6)))

def tex_blueprint(im, col='#7dd3fc'):
    im = tex_grid(im, '#12355e', persp=False)
    return im

def vignette(im, s=.55):
    W, H = im.size; yy, xx = np.mgrid[0:H, 0:W]
    r = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 1.5
    return img(arr(im) * (1 - s * np.clip(r, 0, 1) ** 2)[..., None])

def grain(im, a=5, seed=1):
    return img(arr(im) + np.random.default_rng(seed).normal(0, a, (im.size[1], im.size[0], 1)))

# ---------------- icon ----------------
def icon(name, size, color, stroke=1.4, filled=False):
    p = ICONS + ('filled/' if filled else 'outline/') + name + '.svg'
    svg = open(p).read().replace('currentColor', color)
    svg = re.sub(r'stroke-width="[\d.]+"', f'stroke-width="{stroke}"', svg)
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert('RGBA')

def hero(im, name, color, size=.95, pos=(.66, .6), rot=-12, alpha=.55, filled=False, stroke=1.3):
    W, H = im.size; sz = int(W * size)
    ic = icon(name, sz, color, stroke, filled).rotate(rot, resample=Image.BICUBIC, expand=True)
    a = ic.getchannel('A').point(lambda v: int(v * alpha))
    x, y = int(W * pos[0] - ic.width / 2), int(H * pos[1] - ic.height / 2)
    glow = Image.new('L', im.size, 0); glow.paste(ic.getchannel('A'), (x, y))
    im = over(im, rgb(color), glow.filter(ImageFilter.GaussianBlur(W * .03)).point(lambda v: int(v * .55)))
    m = Image.new('L', im.size, 0); m.paste(a, (x, y))
    return over(im, rgb(color), m)

# ---------------- decades ----------------
def dec70(W, H):
    im = gradient(W, H, '#2a1206', '#120703', 90); d = ImageDraw.Draw(im)
    cx, cy = W * .5, H * 1.08
    for i, c in enumerate(['#e85d04', '#f48c06', '#faa307', '#d00000', '#9d0208']):
        r = W * (1.0 - i * .13); d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rgb(c))
    r = W * .34; d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(42, 18, 6))
    return grain(im, 9)

def dec80(W, H):
    im = gradient(W, H, '#14022e', '#4a0a52', 90); hz = int(H * .6)
    sun = Image.new('L', im.size, 0); sd = ImageDraw.Draw(sun); sd.ellipse([W * .25, hz - W * .5, W * .75, hz], fill=255)
    y, g = hz - W * .22, 3
    while y < hz: sd.rectangle([0, y, W, y + g], fill=0); y += 16; g += 1.3
    im.paste(gradient(W, H, '#ffd166', '#ff2e88', 90), (0, 0), sun)
    ImageDraw.Draw(im).rectangle([0, hz, W, H], fill=(10, 1, 22))
    im = tex_grid(im, '#ff2bd6')
    return tex_stars(im, 3, 120)

def dec90(W, H):
    im = gradient(W, H, '#0d9488', '#1e1b4b', 30); d = ImageDraw.Draw(im); rnd = random.Random(90)
    cols = ['#facc15', '#f472b6', '#22d3ee', '#a3e635', '#fb923c']
    for _ in range(16):
        x, y, s = rnd.random() * W, rnd.random() * H, rnd.uniform(18, 46); c = rgb(rnd.choice(cols)); k = rnd.randint(0, 3)
        if k == 0: d.polygon([(x, y - s), (x + s, y + s), (x - s, y + s)], outline=c, width=6)
        elif k == 1: d.ellipse([x - s / 2, y - s / 2, x + s / 2, y + s / 2], fill=c)
        elif k == 2: d.line([(x + i * 10, y + (12 if i % 2 else -12)) for i in range(7)], fill=c, width=6)
        else:
            for j in range(3): d.line([(x, y + j * 10), (x + s, y + j * 10 - s / 2)], fill=c, width=4)
    return im

def dec2000(W, H):
    im = gradient(W, H, '#0ea5e9', '#1e3a8a', 70)
    im = screen(im, glow_blobs(W, H, [(W * .25, H * .2, W * .22, '#bae6fd'), (W * .8, H * .75, W * .28, '#93c5fd')], 40))
    d = ImageDraw.Draw(im); rnd = random.Random(2000)
    for _ in range(14):
        x, y, r = rnd.random() * W, rnd.random() * H, rnd.uniform(12, 50)
        d.ellipse([x - r, y - r, x + r, y + r], outline=(220, 240, 255), width=3)
        d.ellipse([x - r * .55, y - r * .7, x - r * .1, y - r * .35], fill=(255, 255, 255))
    return im

def dec2010(W, H):
    im = gradient(W, H, '#f97316', '#db2777', 45)
    im = screen(im, gradient(W, H, '#000000', '#6d28d9', 120))
    d = ImageDraw.Draw(im)
    for i, a in enumerate((90, 60, 35)):
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon([(0, H * (.25 + i * .25)), (W, H * (.05 + i * .25)), (W, H), (0, H)], fill=a)
        im = over(im, (255, 255, 255), m.point(lambda v: v // 4))
    return im

def dec2020(W, H):
    im = gradient(W, H, '#020617', '#0f172a', 90)
    im = screen(im, glow_blobs(W, H, [(W * .2, H * .3, W * .35, '#22c55e'), (W * .6, H * .2, W * .3, '#06b6d4'), (W * .85, H * .55, W * .3, '#8b5cf6')], W * .12))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle([W * .12, H * .3, W * .88, H * .7], 28, fill=60)
    im = over(im, (255, 255, 255), m)
    ImageDraw.Draw(im).rounded_rectangle([W * .12, H * .3, W * .88, H * .7], 28, outline=(255, 255, 255), width=2)
    return tex_stars(im, 20, 80)

DECADE_BG = {'1970s': dec70, '1980s': dec80, '1990s': dec90, '2000s': dec2000, '2010s': dec2010, '2020s': dec2020}

# ---------------- per-tile designs ----------------
# (gradient c1, c2, [texture calls], icon, icon colour, extra hero kwargs)
GOLD = '#fbbf24'
D = {
 # Genres
 'Sci-Fi': ('#020b1a', '#06283d', [('grid', '#00d9ff'), ('stars', 11, 160)], 'robot', '#22d3ee', {}),
 'Romance': ('#4c0519', '#1a0108', [('bokeh', ['#fb7185', '#f472b6', '#be123c'])], 'heart', '#fda4af', {'filled': True, 'alpha': .35}),
 'Crime': ('#0c0a09', '#292524', [('fog', '#57534e'), ('scan', 25, None)], 'fingerprint', '#facc15', {}),
 'Action': ('#431407', '#0c0a09', [('rays', '#f97316', .5, 1.2, 22, 45), ('fog', '#7c2d12')], 'flame', '#fb923c', {'filled': True, 'alpha': .45}),
 'Comedy': ('#ca8a04', '#9a3412', [('rays', '#fde047', .5, .55, 16, 55), ('half', '#fff7ae', 24, 50)], 'mood-crazy-happy', '#fffbeb', {}),
 'Rom-Com': ('#be185d', '#7e22ce', [('confetti', ['#fde68a', '#fbcfe8', '#ffffff']), ('bokeh', ['#f9a8d4'])], 'hearts', '#fdf2f8', {}),
 'Thriller': ('#030712', '#1f2937', [('scan', 45, ['#dc2626', '#e5e7eb', '#22d3ee'])], 'eye', '#ef4444', {}),
 'Horror': ('#0a0000', '#2a0505', [('fog', '#7f1d1d', 5, .55)], 'skull', '#f87171', {'alpha': .45}),
 'Drama': ('#1e1b4b', '#0b0a1f', [('spot', '#c7d2fe')], 'masks-theater', '#c7d2fe', {}),
 'Family': ('#0f766e', '#134e4a', [('bokeh', ['#fde68a', '#99f6e4'], 21, 16, 8)], 'home-heart', '#fef3c7', {}),
 'Animation': ('#7c3aed', '#db2777', [('half', '#fde047', 20, 70, (0, 1)), ('sparkle', '#ffffff')], 'palette', '#fef9c3', {}),
 'War': ('#1c1917', '#3f3f2a', [('fog', '#78716c', 9, .5)], 'helmet', '#d6d3d1', {}),
 # Themes
 'Christmas': ('#14532d', '#052e16', [('bokeh', ['#fde047', '#ef4444', '#fbbf24'], 31, 18, 10), ('snow',)], 'christmas-tree', '#fef08a', {}),
 'Musicals': ('#4a044e', '#1e1b4b', [('spot', '#f5d0fe')], 'music', '#f0abfc', {}),
 'Sports Movies': ('#064e3b', '#022c22', [('rays', '#34d399', .5, 1.15, 20, 35)], 'trophy', '#fde68a', {}),
 'Space': ('#020617', '#0b1033', [('stars', 12, 600, ('#6d28d9', '#0369a1'))], 'planet', '#fdba74', {'alpha': .6}),
 'Heists': ('#0f172a', '#1e293b', [('grid', '#334155', False)], 'diamond', '#a5f3fc', {}),
 'Superheroes': ('#1e3a8a', '#7f1d1d', [('rays', '#fbbf24', .5, .5, 24, 40), ('half', '#ffffff', 22, 35)], 'bolt', '#fde047', {'filled': True, 'alpha': .5}),
 'Spies': ('#030712', '#111827', [('scan', 30, None)], 'spy', '#e5e7eb', {}),
 'Courtroom': ('#422006', '#1c1009', [('rays', '#fbbf24', .5, -.2, 14, 25)], 'gavel', '#fcd34d', {}),
 'Coming of Age': ('#0369a1', '#f59e0b', [('bokeh', ['#fef3c7', '#bae6fd'], 41, 18, 9)], 'backpack', '#ffffff', {}),
 'Presidents': ('#0b1f4d', '#7f1d1d', [('stars', 77, 260), ('rays', '#ffffff', .5, 1.15, 26, 22)], 'flag', '#f8fafc', {'stroke': 1.3}),
 'Dystopia': ('#1a1a1a', '#3b1d0a', [('fog', '#9a3412', 13, .5), ('scan', 30, ['#f97316'])], 'radioactive', '#fb923c', {}),
 # True Stories
 'Based on a True Story': ('#064e3b', '#022c22', [('half', '#34d399', 26, 35)], 'book', '#a7f3d0', {}),
 'Biopics': ('#134e4a', '#042f2e', [('spot', '#ccfbf1')], 'feather', '#ccfbf1', {}),
 'True Crime': ('#0c0a09', '#1c1917', [('fog', '#44403c'), ('scan', 30, ['#facc15'])], 'fingerprint', '#facc15', {}),
 'History': ('#3f2a14', '#1c1208', [('fog', '#a16207', 17, .35)], 'building-arch', '#fde68a', {}),
 'Documentaries': ('#052e16', '#0f172a', [('spot', '#bbf7d0')], 'camera', '#bbf7d0', {}),
 'Docuseries': ('#022c22', '#082f49', [('scan', 25, None)], 'device-tv', '#99f6e4', {}),
 # Comedy & Talk
 'Late Night & Talk': ('#0b1033', '#312e81', [('stars', 14, 260), ('spot', '#fde68a')], 'microphone-2', '#fde68a', {}),
 'News & Current Affairs': ('#0c4a6e', '#082f49', [('grid', '#155e75', False), ('scan', 20, None)], 'news', '#e0f2fe', {}),
 'Sketch Comedy': ('#c2410c', '#7c2d12', [('half', '#fed7aa', 22, 55)], 'mood-crazy-happy', '#fff7ed', {}),
 'Stand-up': ('#1c0a05', '#3b0f06', [('spot', '#fde68a')], 'microphone', '#fde68a', {'filled': True, 'alpha': .4, 'pos': (.5, .62), 'rot': 0}),
 'Sitcoms': ('#9a3412', '#431407', [('half', '#fdba74', 24, 40, (0, 0))], 'sofa', '#ffedd5', {}),
 'Hindi Comedy & Talk': ('#ea580c', '#9a3412', [('rays', '#fde047', .5, 1.1, 18, 40)], 'mood-happy', '#fff7ed', {}),
 # Unscripted
 'Game Shows': ('#581c87', '#1e1b4b', [('rays', '#e879f9', .5, .5, 24, 40), ('confetti', ['#facc15', '#22d3ee', '#f472b6'])], 'question-mark', '#fde047', {'stroke': 2}),
 'Cooking & Baking': ('#7c2d12', '#451a03', [('bokeh', ['#fdba74', '#fde68a'], 51, 14, 12)], 'chef-hat', '#fff7ed', {}),
 'Reality & Talent': ('#6b21a8', '#0f0726', [('spot', '#f5d0fe'), ('sparkle', '#f0abfc')], 'star', '#fde68a', {'filled': True, 'alpha': .4}),
 'Travel': ('#0e7490', '#164e63', [('topo', '#a5f3fc')], 'plane', '#ecfeff', {}),
 'Home & DIY': ('#0c2a4d', '#0a1b33', [('blue',)], 'tools', '#7dd3fc', {}),
 'Shark Tank & Business': ('#022c22', '#0f172a', [('chart', '#34d399')], 'briefcase', '#d1fae5', {}),
 'Hindi Reality': ('#7e22ce', '#be185d', [('spot', '#fde68a'), ('sparkle', '#fde68a')], 'microphone-2', '#fde68a', {}),
 # Hindi / Kids
 'Movies': ('#9d174d', '#c2410c', [('rays', '#fde047', .5, 1.15, 20, 45), ('sparkle', '#fde68a'), ('bokeh', ['#fbbf24', '#f472b6'], 71, 12, 10)], 'movie', '#fef3c7', {}),
 'Decades': ('#9a3412', '#431407', [('rays', '#fdba74', .5, 1.1, 18, 30)], 'hourglass', '#fed7aa', {}),
 'IMDb Top 250 TV': ('#1c1917', '#3f2d05', [('rays', '#f5c518', .5, 1.15, 20, 35)], 'device-tv', '#f5c518', {}),
 'Shows': ('#c2410c', '#7c2d12', [('half', '#fed7aa', 24, 40)], 'device-tv-old', '#fff7ed', {}),
 'Kids TV': ('#0891b2', '#2563eb', [('half', '#fef08a', 22, 60, (0, 1)), ('sparkle', '#fef08a')], 'device-tv-old', '#fef9c3', {}),
 'Animated Movies': ('#0d9488', '#7c3aed', [('sparkle', '#ffffff'), ('bokeh', ['#fde68a', '#a5f3fc'], 61, 14, 8)], 'wand', '#fef9c3', {}),
}
EXTRA = {('🇮🇳 Hindi', 'Movies'), ('🏆 Top Ranked & Awards', 'IMDb Top 250 TV'), ('🎬 Directors', 'Hayao Miyazaki')}
NO_PHOTO = {'Hayao Miyazaki'}
DIRECTOR = ('#111113', '#27272a', [('spot', '#e4e4e7')], 'movie', '#a1a1aa', {'alpha': .18, 'pos': (.5, .5), 'rot': 0, 'size': .7})

def apply(im, t):
    k, *a = t
    f = {'stars': lambda: tex_stars(im, *a), 'grid': lambda: tex_grid(im, *a), 'bokeh': lambda: tex_bokeh(im, *a),
         'snow': lambda: tex_snow(im), 'rays': lambda: tex_rays(im, *a), 'spot': lambda: tex_spotlight(im, *a),
         'half': lambda: tex_halftone(im, *a), 'scan': lambda: tex_scanlines(im, *a), 'fog': lambda: tex_fog(im, *a),
         'confetti': lambda: tex_confetti(im, *a), 'film': lambda: tex_filmstrip(im), 'topo': lambda: tex_topo(im, *a),
         'chart': lambda: tex_chart(im, *a), 'sparkle': lambda: tex_sparkles(im, *a), 'blue': lambda: tex_blueprint(im)}[k]
    return f()

# ---------------- text ----------------
def mkfont(path, size):
    f = ImageFont.truetype(path, size)
    if 'Oswald' in path: f.set_variation_by_axes([650])
    return f

def layouts(text, people):
    w = text.split()
    if people and len(w) > 1: yield [w[0], ' '.join(w[1:])]; return
    yield [text]
    for i in range(1, len(w)): yield [' '.join(w[:i]), ' '.join(w[i:])]
    for i in range(1, len(w)):
        for j in range(i + 1, len(w)): yield [' '.join(w[:i]), ' '.join(w[i:j]), ' '.join(w[j:])]

def fit(text, W, size, font, people):
    best = None
    for lines in layouts(text, people):
        f = mkfont(font, size); w = max(f.getlength(l) for l in lines)
        s = min(size, int(size * W * .8 / w))
        sc = (s, -abs(len(lines[0]) - len(lines[-1])), -len(lines))
        if best is None or sc > best[0]: best = (sc, lines, s)
    return best[1], best[2]

def title(im, text, size, font, people, color=(255, 255, 255), scrim=True):
    W, H = im.size
    lines, _ = fit(text, W, size, font, people)
    f = mkfont(font, size); lh = size * .98; y0 = H * .5 - lh * len(lines) / 2 - size * .08
    if scrim:
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rectangle([0, y0 - size * .2, W, y0 + lh * len(lines) + size * .25], fill=120)
        im = over(im, (0, 0, 0), m.filter(ImageFilter.GaussianBlur(size * .5)))
    sh = Image.new('L', im.size, 0); sd = ImageDraw.Draw(sh)
    for i, l in enumerate(lines): sd.text(((W - f.getlength(l)) / 2, y0 + i * lh + size * .03), l, font=f, fill=230)
    im = over(im, (0, 0, 0), sh.filter(ImageFilter.GaussianBlur(size * .09)))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lines): d.text(((W - f.getlength(l)) / 2, y0 + i * lh), l, font=f, fill=color)
    return im

def frame(im, col=(255, 255, 255), a=45):
    m = Image.new('L', im.size, 0); W, H = im.size; k = int(W * .04)
    ImageDraw.Draw(m).rounded_rectangle([k, k, W - k, H - k], 10, outline=a, width=2)
    return over(im, col, m)

def slug(s):
    s = re.sub(r'[^\w\s&-]', '', s, flags=re.U).strip().lower(); return re.sub(r'[\s&]+', '-', s).strip('-')

# ---------------- build ----------------
def background(name, coll, H=S):
    if coll == '🕰️ Decades': return DECADE_BG[name](S, S)
    c1, c2, tex, ic, icol, kw = DIRECTOR if coll == '🎬 Directors' else D[name]
    im = gradient(S, H, c1, c2)
    for t in tex: im = apply(im, t)
    im = hero(im, ic, icol, **kw)
    return vignette(im, .45)

if __name__ == '__main__':
    data = json.load(open(SRC)); man = {}
    only = set(sys.argv[3].split('|')) if len(sys.argv) > 3 else None
    for c in data:
        ct = c['title']
        if ct not in ('🏆 Top Ranked & Awards', '🎭 Genres', '✨ Themes', '🕰️ Decades', '📖 True Stories', '🎙️ Comedy & Talk', '🎲 Unscripted', '🇮🇳 Hindi', '👶 Kids', '🎬 Directors'): continue
        tiles = [f for f in c['folders'] if not f.get('coverImageUrl') or 'placehold.co' in f['coverImageUrl'] or (ct, f['title']) in EXTRA]
        if ct == '🎬 Directors': tiles = [f for f in tiles if f['title'] in NO_PHOTO]
        if not tiles: continue
        people = ct == '🎬 Directors'; font = OSWALD if ct == '🕰️ Decades' else BEBAS
        lab = (lambda t: t) if ct == '🕰️ Decades' else (lambda t: t.upper())
        size = 124
        for f in tiles: size = min(size, fit(lab(f['title']), S, 124, font, people)[1])
        size = max(size, 96)
        os.makedirs(f'{OUT}/{slug(ct)}', exist_ok=True)
        for f in tiles:
            if only and f['title'] not in only: continue
            im = background(f['title'], ct, 900 if ct == '🎬 Directors' else S)
            col = rgb(GOLD) if ct == '🕰️ Decades' else (255, 255, 255)
            im = title(im, lab(f['title']), size, font, people, col, scrim=ct != '🕰️ Decades')
            im = grain(frame(im), 3)
            p = f'{slug(ct)}/{slug(f["title"])}.jpg'
            im.save(f'{OUT}/{p}', quality=88, optimize=True); man[f'{ct}||{f["title"]}'] = p
        print(ct, len(tiles), 'size', size)
    json.dump(man, open(f'{OUT}/tiles.json', 'w'), ensure_ascii=False, indent=1)
    print('total', len(man))
