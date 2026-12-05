"""Daily posting plan for KajiStat: which file goes where, when, in which language.

Language rotation (one page, bilingual): even calendar day -> video BM + photo EN + Threads EN,
odd day -> video EN + photo BM + Threads BM. Override with spec["rotation"] = "bm-video" | "en-video".

Times are Asia/Kuala_Lumpur, chosen from 2026 timing studies (see GUIDE.md "Posting schedule"):
  Photo:   12:00 weekdays (start of lunch), 11:00 weekends.
  Threads: chain at 12:45 (lunch) and the day's video at 21:15 (night). Owner's call on 5 Dec 2026:
           his Malaysian student audience is on Threads at lunch and at night. Check against Threads
           insights after 30 days (global studies put Threads peaks on weekday mornings).
  Video:   20:30 every day (Malaysian TikTok/Reels prime time is 19:00-22:00).
"""
import os, datetime

SLOTS = {
    'weekday': {'photo': '12:00', 'threads': '12:45', 'video': '20:30', 'threads_video': '21:15'},
    'weekend': {'photo': '11:00', 'threads': '12:45', 'video': '20:30', 'threads_video': '21:15'},
}
PLATFORMS = {
    'threads': ['Threads (chain)'],
    'photo': ['Facebook Page', 'Instagram (feed)', 'TikTok (photo)'],
    'video': ['TikTok', 'Instagram (Reels)', 'Facebook Page (Reels)'],
    'threads_video': ['Threads (video + short hook)'],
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
    files['threads_video'] = files['video']
    rows = []
    for key in ('photo', 'threads', 'video', 'threads_video'):
        for plat in PLATFORMS[key]:
            rows.append((s[key], plat, files[key]))
    rows.sort()
    md = ['# Posting plan — %s (%s)\n' % (date, d.strftime('%A')),
          'Video: **%s** · Photo: **%s** · Threads: **%s**. Captions: bilingual, the post\'s language first (captions.md).\n' % (v.upper(), p.upper(), t.upper()),
          '| Time (MYT) | Platform | File |', '| --- | --- | --- |']
    md += ['| %s | %s | %s |' % r for r in rows]
    md += ['', 'Comments: reply in the evening session after approval; never promise prices, refunds or features not in GUIDE.md.']
    open(os.path.join(out, 'plan.md'), 'w').write('\n'.join(md) + '\n')
    return rows
