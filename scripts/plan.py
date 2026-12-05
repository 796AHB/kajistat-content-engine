"""Daily posting plan for KajiStat: which file goes where, when, in which language.

Language rotation (one page, bilingual): even calendar day -> video BM + photo EN + Threads EN,
odd day -> video EN + photo BM + Threads BM. Override with spec["rotation"] = "bm-video" | "en-video".

Times are Asia/Kuala_Lumpur, chosen from 2026 timing studies (see GUIDE.md "Posting schedule"):
  Threads: weekday mornings, weekends late morning (Threads engagement drops in the evening).
  Photo:   lunch break on weekdays, late morning on weekends.
  Video:   20:30 every day (Malaysian TikTok/Reels prime time is 19:00-22:00).
"""
import os, datetime

SLOTS = {
    'weekday': {'threads': '09:00', 'photo': '12:30', 'video': '20:30'},
    'weekend': {'threads': '10:00', 'photo': '11:00', 'video': '20:30'},
}
PLATFORMS = {
    'threads': ['Threads'],
    'photo': ['Facebook Page', 'Instagram (feed)', 'TikTok (photo)'],
    'video': ['TikTok', 'Instagram (Reels)', 'Facebook Page (Reels)'],
}


def rotation(spec):
    r = spec.get('rotation')
    if r in ('bm-video', 'en-video'): return r
    d = datetime.date.fromisoformat(spec['date'])
    return 'bm-video' if d.day % 2 == 0 else 'en-video'


def pairs(spec):
    rot = rotation(spec)
    v = 'bm' if rot == 'bm-video' else 'en'
    p = 'en' if v == 'bm' else 'bm'
    t = spec.get('threads', {}).get('lang', p)
    return v, p, t


def write(spec, out):
    date, slug = spec['date'], spec['slug']
    d = datetime.date.fromisoformat(date)
    kind = 'weekend' if d.weekday() >= 5 else 'weekday'
    s = SLOTS[kind]; v, p, t = pairs(spec)
    files = {
        'video': 'KajiStat-%s-%s-%s.mp4' % (v.upper(), date, slug),
        'photo': 'KajiStat-%s-%s-%s.png' % (p.upper(), date, slug),
        'threads': 'threads.md (%s)' % t.upper(),
    }
    rows = []
    for key in ('threads', 'photo', 'video'):
        for plat in PLATFORMS[key]:
            rows.append((s[key], plat, files[key]))
    rows.sort()
    md = ['# Posting plan — %s (%s)\n' % (date, d.strftime('%A')),
          'Video: **%s** · Photo: **%s** · Threads: **%s**. Captions: bilingual, the post\'s language first (captions.md).\n' % (v.upper(), p.upper(), t.upper()),
          '| Time (MYT) | Platform | File |', '| --- | --- | --- |']
    md += ['| %s | %s | %s |' % r for r in rows]
    md += ['', 'Comments: reply in the morning session after approval; never promise prices, refunds or features not in GUIDE.md.']
    open(os.path.join(out, 'plan.md'), 'w').write('\n'.join(md) + '\n')
    return rows
