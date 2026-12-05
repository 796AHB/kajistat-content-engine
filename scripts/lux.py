"""KajiStat — premium (Apple-style) design system: video scenes + posters."""
import os, math, subprocess, functools, wave, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

FD = '/usr/share/fonts/opentype/inter/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SH = os.path.join(ROOT, 'work', 'shots') + '/'
OUT = os.path.join(ROOT, 'work', 'tmp') + '/'
os.makedirs(OUT, exist_ok=True)
FPS = 30

THEMES = {
    'light': dict(bg=(245, 245, 247), fg=(29, 29, 31), sec=(110, 110, 115), link=(0, 113, 227), hair=(210, 210, 215)),
    'dark': dict(bg=(0, 0, 0), fg=(245, 245, 247), sec=(134, 134, 139), link=(41, 151, 255), hair=(50, 50, 54)),
}
GRAD = [(94, 92, 230), (175, 82, 222), (255, 92, 138)]


@functools.lru_cache(None)
def font(w, size, display=True):
    return ImageFont.truetype(FD + ('InterDisplay-%s.otf' if display else 'Inter-%s.otf') % w, size)


def gradient(w, h, cols=GRAD):
    x = np.linspace(0, 1, w)[None, :, None]
    n = len(cols) - 1
    seg = np.clip((x * n).astype(int), 0, n - 1)
    f = x * n - seg
    c = np.array(cols, dtype=float)
    a = c[seg[..., 0]]; b = c[seg[..., 0] + 1]
    row = a * (1 - f) + b * f
    arr = np.repeat(row, h, axis=0).astype(np.uint8)
    return Image.fromarray(arr, 'RGB')


@functools.lru_cache(None)
def txt(text, size, w='SemiBold', color=(29, 29, 31), grad=False, track=None):
    f = font(w, size)
    tr = -0.022 * size if track is None else track
    asc, desc = f.getmetrics()
    widths = [f.getlength(ch) for ch in text]
    tw = int(sum(widths) + tr * (len(text) - 1)) + 8
    mask = Image.new('L', (tw, asc + desc + 8), 0)
    d = ImageDraw.Draw(mask); x = 4
    for ch, wd in zip(text, widths):
        d.text((x, 4), ch, font=f, fill=255); x += wd + tr
    bb = mask.getbbox()
    mask = mask.crop((0, 0, tw, asc + desc + 8))
    if grad:
        fill = gradient(mask.width, mask.height).convert('RGBA')
    else:
        fill = Image.new('RGBA', mask.size, color + (255,))
    fill.putalpha(mask)
    return fill


def wrap(text, size, maxw, w='Medium', color=(110, 110, 115), lh=1.28, align='c'):
    f = font(w, size); words = text.split(' '); lines = []; cur = ''
    for wd in words:
        tr = (cur + ' ' + wd).strip()
        if f.getlength(tr) <= maxw or not cur: cur = tr
        else: lines.append(cur); cur = wd
    lines.append(cur)
    ims = [txt(l, size, w, color, track=-0.01 * size) for l in lines]
    step = int(size * lh)
    out = Image.new('RGBA', (max(i.width for i in ims), step * (len(ims) - 1) + ims[-1].height), (0, 0, 0, 0))
    for k, im in enumerate(ims):
        out.alpha_composite(im, ((out.width - im.width) // 2 if align == 'c' else 0, k * step))
    return out


def put(c, im, cx, cy, alpha=1.0, scale=1.0, anchor='c'):
    if alpha <= 0.003: return
    if abs(scale - 1) > 0.002:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BICUBIC)
    if alpha < 0.999:
        im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    x = int(cx - im.width / 2) if anchor != 'l' else int(cx)
    y = int(cy - im.height / 2) if anchor != 't' else int(cy)
    x0, y0 = max(0, -x), max(0, -y)
    x1, y1 = min(im.width, c.width - x), min(im.height, c.height - y)
    if x1 <= x0 or y1 <= y0: return
    c.alpha_composite(im.crop((x0, y0, x1, y1)), (x + x0, y + y0))


# ---------- easing ----------
def clamp(v, a=0.0, b=1.0): return max(a, min(b, v))
def prog(t, t0, d): return clamp((t - t0) / d) if d > 0 else (1.0 if t >= t0 else 0.0)
def eo(p): return 1 - (1 - p) ** 4
def eio(p): return 0.5 - 0.5 * math.cos(math.pi * p)


def rise(c, im, cx, cy, t, t0, d=0.9, dist=36):
    p = prog(t, t0, d)
    if p <= 0: return
    put(c, im, cx, cy + dist * (1 - eo(p)), alpha=eo(p))


# ---------- devices ----------
def soft_shadow(size, box, radius, alpha, blur):
    a = Image.new('L', size, 0)
    ImageDraw.Draw(a).rounded_rectangle(box, radius=radius, fill=alpha)
    a = a.filter(ImageFilter.GaussianBlur(blur))
    s = Image.new('RGBA', size, (0, 0, 0, 0)); s.putalpha(a); return s


@functools.lru_cache(None)
def phone_kit(sw, theme):
    sh = int(sw * 2.16); bz = int(sw * 0.035); r = int(sw * 0.15)
    ow, oh = sw + 2 * bz, sh + 2 * bz; m = 140
    can = (ow + 2 * m, oh + 2 * m)
    shadow = soft_shadow(can, (m + 20, m + 60, m + ow - 20, m + oh + 40), r, 90 if theme == 'light' else 0, 50)
    body = Image.new('RGBA', can, (0, 0, 0, 0)); d = ImageDraw.Draw(body)
    ring = (200, 200, 206) if theme == 'light' else (70, 70, 76)
    d.rounded_rectangle((m - 4, m - 4, m + ow + 4, m + oh + 4), radius=r + bz + 4, fill=ring)
    d.rounded_rectangle((m, m, m + ow, m + oh), radius=r + bz, fill=(12, 12, 14))
    hole = Image.new('L', can, 0)
    ImageDraw.Draw(hole).rounded_rectangle((m + bz, m + bz, m + bz + sw, m + bz + sh), radius=r, fill=255)
    body.putalpha(ImageChops.subtract(body.getchannel('A'), hole))
    island = Image.new('RGBA', can, (0, 0, 0, 0))
    iw, ih = int(sw * 0.30), int(sw * 0.085)
    ImageDraw.Draw(island).rounded_rectangle((m + bz + (sw - iw) // 2, m + bz + int(sw * 0.03), m + bz + (sw + iw) // 2, m + bz + int(sw * 0.03) + ih), radius=ih // 2, fill=(5, 5, 6))
    mask = Image.new('L', (sw, sh), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=r, fill=255)
    return dict(sw=sw, sh=sh, bz=bz, m=m, shadow=shadow, body=body, island=island, mask=mask, size=can)


@functools.lru_cache(None)
def scaled(name, width):
    im = Image.open(SH + name).convert('RGB')
    return im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)


def status_bar(sw):
    bar = Image.new('RGBA', (sw, int(sw * 0.13)), (255, 255, 255, 255))
    d = ImageDraw.Draw(bar)
    t = txt('9:41', int(sw * 0.042), 'SemiBold', (20, 20, 22))
    bar.alpha_composite(t, (int(sw * 0.1), int(sw * 0.045)))
    x = sw - int(sw * 0.2); y = int(sw * 0.06)
    for i in range(4):
        h = 6 + i * 4; d.rounded_rectangle((x + i * 10, y + 18 - h, x + i * 10 + 6, y + 18), 2, fill=(20, 20, 22))
    d.rounded_rectangle((x + 52, y + 2, x + 90, y + 20), 5, outline=(20, 20, 22), width=2)
    d.rounded_rectangle((x + 55, y + 5, x + 82, y + 17), 3, fill=(20, 20, 22))
    return bar


def phone_img(name, scroll, sw=560, theme='light'):
    k = phone_kit(sw, theme)
    src = scaled(name, k['sw'])
    sb = status_bar(k['sw'])
    avail = k['sh'] - sb.height
    s = int(clamp(scroll, 0, max(0, src.height - avail)))
    scr = Image.new('RGB', (k['sw'], k['sh']), (255, 255, 255))
    scr.paste(src.crop((0, s, k['sw'], s + avail)), (0, sb.height))
    scr = scr.convert('RGBA'); scr.alpha_composite(sb, (0, 0)); scr.putalpha(k['mask'])
    out = k['shadow'].copy(); m, bz = k['m'], k['bz']
    out.alpha_composite(scr, (m + bz, m + bz)); out.alpha_composite(k['body']); out.alpha_composite(k['island'])
    return out


@functools.lru_cache(None)
def laptop_kit(sw, theme):
    sh = int(sw * 0.625); bz = int(sw * 0.025); top = int(sw * 0.03)
    lw, lh = sw + 2 * bz, sh + bz + top
    bw, bh = int(lw * 1.14), int(sw * 0.028)
    m = 120
    can = (bw + 2 * m, lh + bh + 2 * m)
    cx = can[0] // 2
    shadow = soft_shadow(can, (cx - bw // 2 + 30, m + lh - 10, cx + bw // 2 - 30, m + lh + bh + 30), 30, 110 if theme == 'light' else 0, 40)
    body = Image.new('RGBA', can, (0, 0, 0, 0)); d = ImageDraw.Draw(body)
    lx = cx - lw // 2
    rim = (190, 190, 196) if theme == 'light' else (80, 80, 86)
    d.rounded_rectangle((lx - 3, m - 3, lx + lw + 3, m + lh + 3), radius=int(sw * 0.03) + 3, fill=rim)
    d.rounded_rectangle((lx, m, lx + lw, m + lh), radius=int(sw * 0.03), fill=(12, 12, 14))
    hole = Image.new('L', can, 0)
    ImageDraw.Draw(hole).rectangle((lx + bz, m + top, lx + bz + sw, m + top + sh), fill=255)
    body.putalpha(ImageChops.subtract(body.getchannel('A'), hole))
    base = gradient(bw, bh, [(200, 200, 205), (232, 232, 236), (200, 200, 205)] if theme == 'light' else [(90, 90, 96), (150, 150, 156), (90, 90, 96)]).convert('RGBA')
    bm = Image.new('L', (bw, bh), 0)
    ImageDraw.Draw(bm).rounded_rectangle((0, -bh, bw - 1, bh - 1), radius=bh, fill=255)
    base.putalpha(bm)
    ImageDraw.Draw(base).rounded_rectangle((bw // 2 - int(bw * 0.07), 0, bw // 2 + int(bw * 0.07), int(bh * 0.4)), radius=6, fill=(170, 170, 176) if theme == 'light' else (60, 60, 66))
    body.alpha_composite(base, (cx - bw // 2, m + lh))
    return dict(sw=sw, sh=sh, x=lx + bz, y=m + top, shadow=shadow, body=body)


def laptop_img(name, scroll, sw=900, theme='light'):
    k = laptop_kit(sw, theme)
    src = scaled(name, k['sw'])
    s = int(clamp(scroll, 0, max(0, src.height - k['sh'])))
    scr = src.crop((0, s, k['sw'], s + k['sh']))
    out = k['shadow'].copy(); out.paste(scr, (k['x'], k['y'])); out.alpha_composite(k['body'])
    return out


def wordmark(size, theme):
    th = THEMES[theme]
    a = txt('KajiStat', size, 'SemiBold', th['fg'])
    b = txt(' AI', size, 'SemiBold', grad=True)
    im = Image.new('RGBA', (a.width + b.width - 6, max(a.height, b.height)), (0, 0, 0, 0))
    im.alpha_composite(a, (0, 0)); im.alpha_composite(b, (a.width - 6, 0))
    return im


# ---------- brand mark (Trend K) ----------
ICON_DIR = os.path.join(ROOT, 'assets', 'brand')


@functools.lru_cache(None)
def icon(size):
    src = 'kajistat-favicon-48.png' if size <= 40 else 'kajistat-icon-1024.png'
    im = Image.open(os.path.join(ICON_DIR, src)).convert('RGBA')
    return im.resize((int(size), int(size)), Image.LANCZOS)


@functools.lru_cache(None)
def lockup(h, theme):
    """icon + wordmark, h = icon height"""
    ic = icon(h)
    wm = wordmark(int(h * 0.62), theme)
    gap = int(h * 0.30)
    im = Image.new('RGBA', (ic.width + gap + wm.width, max(ic.height, wm.height)), (0, 0, 0, 0))
    im.alpha_composite(ic, (0, (im.height - ic.height) // 2))
    im.alpha_composite(wm, (ic.width + gap, (im.height - wm.height) // 2 - int(h * 0.02)))
    return im


# ---------- video scenes ----------
W, H = 1080, 1920


def L(text, size, kind='fg', t0=0.0, w='SemiBold'):
    return (text, size, kind, t0, w)


def line_img(spec, theme):
    spec = list(spec) + ['SemiBold'] * (5 - len(spec))
    text, size, kind, t0, w = spec[:5]
    th = THEMES[theme]
    if kind == 'grad': return txt(text, size, w, grad=True)
    return txt(text, size, w, th[kind])


def stack(c, t, lines, theme, cy, gap=None):
    ims = [line_img(l, theme) for l in lines]
    gaps = [gap if gap is not None else int(l[1] * 0.12) for l in lines]
    tot = sum(i.height for i in ims) + sum(gaps[1:])
    y = cy - tot / 2
    for k, (im, l) in enumerate(zip(ims, lines)):
        if k: y += gaps[k]
        rise(c, im, W / 2, y + im.height / 2, t, l[3])
        y += im.height


def sc_type(t, c, theme, lines, cy=H / 2 - 40):
    stack(c, t, lines, theme, cy)


def sc_device(t, c, theme, lines, device, shot, s0=0, s1=0, st=1.2, sd=3.5, cy=420, dy=1180, size=None):
    stack(c, t, lines, theme, cy)
    sc = s0 + (s1 - s0) * eio(prog(t, st, sd))
    if device == 'phone': im = phone_img(shot, sc, size or 560, theme)
    else: im = laptop_img(shot, sc, size or 940, theme)
    p = eo(prog(t, 0.35, 1.3))
    zoom = 1.0 if device == 'phone' else 1.0 + 0.10 * eio(prog(t, 1.0, 4.5))
    put(c, im, W / 2, dy + 160 * (1 - p), alpha=p, scale=(0.94 + 0.06 * p) * zoom)


def sc_list(t, c, theme, title, items, t0=0.9, dt=0.32, cols=1, size=52):
    th = THEMES[theme]
    rise(c, line_img(title, theme), W / 2, 430, t, title[3])
    rows = math.ceil(len(items) / cols)
    rh = int(size * 2.1)
    y0 = 1000 - rows * rh / 2
    colw = 860 / cols
    for i, s in enumerate(items):
        r, k = divmod(i, cols) if cols > 1 else (i, 0)
        cx = 110 + colw * k + colw / 2 if cols > 1 else W / 2
        y = y0 + r * rh + rh / 2
        p = eo(prog(t, t0 + i * dt, 0.8))
        if p <= 0: continue
        put(c, txt(s, size, 'Medium', th['fg']), cx, y + 20 * (1 - p), alpha=p)
        hl = Image.new('RGBA', (int(colw - 40), 2), th['hair'] + (255,))
        put(c, hl, cx, y + rh / 2, alpha=p * 0.9)


END_TXT = {'bm': ('Analisis. Tulis. Siap.', 'Langganan kini dibuka.'), 'en': ('Analyse. Write. Done.', 'Subscriptions now open.')}


def sc_end(t, c, theme='dark', lang='bm'):
    th = THEMES[theme]; a_, b_ = END_TXT[lang]
    g = Image.new('RGBA', (900, 900), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((200, 250, 700, 650), fill=(120, 80, 230, 70))
    put(c, g.filter(ImageFilter.GaussianBlur(120)), W / 2, 860, alpha=eo(prog(t, 0, 1.5)))
    rise(c, icon(210), W / 2, 625, t, 0.0, 1.0)
    rise(c, wordmark(124, theme), W / 2, 830, t, 0.2, 1.0)
    rise(c, txt(a_, 50, 'Medium', th['sec']), W / 2, 948, t, 0.5, 1.0)
    rise(c, txt(b_, 46, 'SemiBold', th['fg']), W / 2, 1180, t, 1.1, 1.0)
    rise(c, txt('kajistat.web.app  ›', 44, 'Medium', th['link']), W / 2, 1255, t, 1.4, 1.0)


SCN = dict(type=sc_type, device=sc_device, list=sc_list, end=sc_end)


def render_frame(kind, t, dur, kw):
    theme = kw.get('theme', 'dark')
    c = Image.new('RGBA', (W, H), THEMES[theme]['bg'] + (255,))
    SCN[kind](t, c, **kw)
    fo = prog(t, dur - 0.3, 0.3)  # fade out to bg at end
    if fo > 0 and kind != 'end':
        c = Image.blend(c, Image.new('RGBA', (W, H), THEMES[theme]['bg'] + (255,)), eio(fo))
    if kind == 'end':
        c = Image.blend(c, Image.new('RGBA', (W, H), (0, 0, 0, 255)), eio(prog(t, dur - 0.5, 0.5)))
    return c


def render_scene(vid, idx, kind, dur, kw):
    n = int(round(dur * FPS))
    tmp = OUT + '%s_%02d.tmp.mp4' % (vid, idx)
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(FPS),
           '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', tmp]
    pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for k in range(n):
        pr.stdin.write(render_frame(kind, k / FPS, dur, kw).convert('RGB').tobytes())
    pr.stdin.close()
    if pr.wait() == 0: os.replace(tmp, OUT + '%s_%02d.mp4' % (vid, idx))


