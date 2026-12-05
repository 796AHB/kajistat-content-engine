"""Poster (4:5, 1080x1350) templates, driven by JSON specs."""
from lux import *

PW_, PH_ = 1080, 1350


def canvas(theme):
    return Image.new('RGBA', (PW_, PH_), THEMES[theme]['bg'] + (255,))


def head(c, theme, lines, y0=150):
    th = THEMES[theme]; y = y0
    for ln in lines:
        text, size, kind = ln[0], ln[1], ln[2]
        w = ln[3] if len(ln) > 3 else 'SemiBold'
        im = txt(text, size, w, grad=True) if kind == 'grad' else txt(text, size, w, th[kind])
        put(c, im, PW_ / 2, y, anchor='t'); y += im.height + int(size * 0.06)
    return y


def sub(c, theme, text, y, maxw=900):
    if text: put(c, wrap(text, 36, maxw, color=THEMES[theme]['sec']), PW_ / 2, y)


def link(c, theme, y, text):
    if text: put(c, txt(text + '  ›', 34, 'Medium', THEMES[theme]['link']), PW_ / 2, y)


def mark(c, theme, y=PH_ - 72):
    put(c, lockup(52, theme), PW_ / 2, y)


def brand_top(c, theme):
    put(c, lockup(40, theme), PW_ / 2, 56)


def hero_phone(s):
    t = s['theme']; c = canvas(t); y = head(c, t, s['lines'], s.get('y0', 110))
    sub(c, t, s.get('sub'), y + 50); link(c, t, y + 125, s.get('link'))
    put(c, phone_img(s['shot'], s.get('scroll', 0), 520, t), PW_ / 2, s.get('dy', 1330))
    return c


def hero_laptop(s):
    t = s['theme']; c = canvas(t); y = head(c, t, s['lines'], s.get('y0', 120))
    sub(c, t, s.get('sub'), y + 50); link(c, t, y + 120, s.get('link'))
    put(c, laptop_img(s['shot'], s.get('scroll', 0), 1040, t), PW_ / 2, s.get('dy', 1110))
    return c


def two_phones(s):
    t = s['theme']; c = canvas(t); head(c, t, s['lines'], s.get('y0', 110))
    a, b = s['shots']
    put(c, phone_img(b[0], b[1], 430, t), PW_ / 2 + 170, 1150)
    put(c, phone_img(a[0], a[1], 430, t), PW_ / 2 - 170, 1100)
    return c


def steps(s):
    t = s['theme']; th = THEMES[t]; c = canvas(t); y = head(c, t, s['lines'], s.get('y0', 120))
    y0 = y + 90; n = len(s['steps']); gap = 190 if n <= 4 else 150
    for i, (a, b) in enumerate(s['steps']):
        yy = y0 + i * gap
        put(c, txt(str(i + 1), 96, 'Light', grad=True), 170, yy + 50)
        put(c, txt(a, 44 if len(a) < 34 else 40, 'SemiBold', th['fg']), 270, yy + 25, anchor='l')
        put(c, txt(b, 34, 'Medium', th['sec']), 270, yy + 82, anchor='l')
        if i < n - 1: put(c, Image.new('RGBA', (840, 2), th['hair'] + (255,)), PW_ / 2, yy + gap - 40)
    return c


def biglist(s):
    t = s['theme']; th = THEMES[t]; c = canvas(t)
    y0 = 150
    if s.get('big'):
        put(c, txt(s['big'], 300, 'Bold', grad=True), PW_ / 2, 260); y0 = 420
    y = head(c, t, s['lines'], y0)
    items = s['items']; cols = 2 if len(items) > 5 else 1
    for i, it in enumerate(items):
        r, k = divmod(i, cols) if cols == 2 else (i, 0)
        cx = 300 + k * 480 if cols == 2 else PW_ / 2
        yy = y + 70 + r * 92
        put(c, txt(it, 40, 'Medium', th['fg']), cx, yy)
        put(c, Image.new('RGBA', (400 if cols == 2 else 760, 2), th['hair'] + (255,)), cx, yy + 46)
    return c


def text(s):
    t = s['theme']; c = canvas(t); y = head(c, t, s['lines'], s.get('y0', 320))
    if s.get('body'): put(c, wrap(s['body'], 38, 800, color=THEMES[t]['sec']), PW_ / 2, y + 140)
    mark(c, t)
    return c


def qa(s):
    t = s['theme']; th = THEMES[t]; c = canvas(t); head(c, t, s['lines'], 140)
    for i, (q, a) in enumerate(s['qa']):
        yy = 400 + i * 205
        put(c, txt(q, 48, 'SemiBold', th['fg']), 120, yy, anchor='l')
        put(c, txt(a, 38, 'Medium', th['sec']), 120, yy + 62, anchor='l')
        put(c, Image.new('RGBA', (840, 2), th['hair'] + (255,)), PW_ / 2, yy + 130)
    mark(c, t)
    return c


def cta(s):
    t = 'dark'; th = THEMES[t]; c = canvas(t)
    lang = s.get('lang', 'bm')
    a_, b_ = END_TXT[lang]
    g = Image.new('RGBA', (1000, 1000), (0, 0, 0, 0))
    ImageDraw.Draw(g).ellipse((200, 300, 800, 700), fill=(120, 80, 230, 90))
    put(c, g.filter(ImageFilter.GaussianBlur(140)), PW_ / 2, 600)
    put(c, icon(190), PW_ / 2, 330)
    put(c, wordmark(140, t), PW_ / 2, 525)
    put(c, txt(s.get('tagline', a_), 52, 'Medium', th['sec']), PW_ / 2, 650)
    put(c, txt(s.get('headline', b_), 56, 'SemiBold', th['fg']), PW_ / 2, 860)
    put(c, txt('kajistat.web.app  ›', 44, 'Medium', th['link']), PW_ / 2, 945)
    return c


TEMPLATES = dict(hero_phone=hero_phone, hero_laptop=hero_laptop, two_phones=two_phones, steps=steps,
                 biglist=biglist, text=text, qa=qa, cta=cta)


def render_poster(spec, path):
    c = TEMPLATES[spec['template']](spec)
    if spec['template'] not in ('text', 'qa', 'cta'):
        brand_top(c, spec.get('theme', 'dark'))
    c.convert('RGB').save(path, optimize=True)
