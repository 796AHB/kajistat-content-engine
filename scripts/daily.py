"""Render one day's KajiStat content (BM + EN: 1 video + 1 poster each) from a JSON spec.

Usage:
  python3 scripts/daily.py specs/2026-12-06.json            # full render
  python3 scripts/daily.py specs/2026-12-06.json --preview  # contact sheets only (fast check)
Outputs: work/out/<date>/  (videos, posters, captions.md, check sheets)
"""
import sys, os, json, subprocess
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lux import render_scene, render_frame, OUT as TMP, Image, ROOT
from posters import render_poster
import pickmusic

CREDIT = {'bm': 'Muzik: "%s" oleh Tanner Helland (CC BY 4.0)', 'en': 'Music: "%s" by Tanner Helland (CC BY 4.0)'}
END = {'bm': ['end', 3.6, {'theme': 'dark', 'lang': 'bm'}], 'en': ['end', 3.6, {'theme': 'dark', 'lang': 'en'}]}


def scenes(lang, spec):
    sc = [list(s) for s in spec[lang]['video']]
    if not sc or sc[-1][0] != 'end': sc.append(END[lang])
    return sc


def _job(a):
    vid, i, kind, dur, kw = a
    render_scene(vid, i, kind, dur, kw)
    return vid, i


def sheet(sc, path):
    ims = [render_frame(k, d - 0.45, d, kw).convert('RGB').resize((270, 480)) for k, d, kw in sc]
    s = Image.new('RGB', (270 * len(ims), 480))
    for i, im in enumerate(ims): s.paste(im, (i * 270, 0))
    s.save(path, quality=85)


def main():
    spec = json.load(open(sys.argv[1])); preview = '--preview' in sys.argv
    date, slug = spec['date'], spec['slug']
    out = os.path.join(ROOT, 'work', 'out', date); os.makedirs(out, exist_ok=True)
    jobs = []
    for lang in ('bm', 'en'):
        sc = scenes(lang, spec)
        sheet(sc, os.path.join(out, 'check-video-%s.jpg' % lang))
        render_poster(spec[lang]['poster'], os.path.join(out, 'KajiStat-%s-%s-%s.png' % (lang.upper(), date, slug)))
        for i, (k, d, kw) in enumerate(sc): jobs.append(('%s%s' % (lang, date.replace('-', '')), i, k, d, kw))
    if preview:
        print('preview written to', out); return
    with Pool(min(8, os.cpu_count() or 2)) as p:
        list(p.imap_unordered(_job, jobs))
    track = spec['music']['track']; var = int(spec['music'].get('variant', 0))
    a = pickmusic.analyse(track)
    caps = ['# KajiStat daily content — %s\n\nConcept: %s\n' % (date, spec.get('concept', ''))]
    for lang in ('bm', 'en'):
        sc = scenes(lang, spec); dur = sum(d for _, d, _ in sc); vid = '%s%s' % (lang, date.replace('-', ''))
        st = pickmusic.best_starts(a, dur, k=6); start = st[var % len(st)]
        wav = TMP + vid + '.wav'; pickmusic.render(track, start, dur, wav)
        lst = TMP + vid + '_list.txt'
        open(lst, 'w').write(''.join("file '%s_%02d.mp4'\n" % (vid, i) for i in range(len(sc))))
        sil = TMP + vid + '_sil.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', sil], check=True)
        mp4 = os.path.join(out, 'KajiStat-%s-%s-%s.mp4' % (lang.upper(), date, slug))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', sil, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                        '-c:a', 'aac', '-b:a', '256k', '-shortest', mp4], check=True)
        L = spec[lang]
        caps.append('\n## %s\n\n### Video caption\n```\n%s\n%s\n%s\n```\n\n### Photo caption\n```\n%s\n%s\n```\n' % (
            'Bahasa Melayu' if lang == 'bm' else 'English', L['caption_video'].strip(), CREDIT[lang] % track.replace(' (live piano)', ''),
            L.get('hashtags', '#KajiStatAI'), L['caption_poster'].strip(), L.get('hashtags', '#KajiStatAI')))
        print(mp4, round(dur, 1), 's  music', track, round(float(start), 1))
    open(os.path.join(out, 'captions.md'), 'w').write(''.join(caps))
    print('DONE', out)


if __name__ == '__main__':
    main()
