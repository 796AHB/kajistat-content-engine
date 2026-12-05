"""Render one day's KajiStat content from a JSON spec.

Per day: BM + EN video (with voice-over when VO files are given), BM + EN poster, one Threads chain,
captions, and a posting plan.

Usage:
  python3 scripts/daily.py specs/2026-12-06.json                    # full render, music only
  python3 scripts/daily.py specs/2026-12-06.json --vo work/vo/2026-12-06  # full render with bm.wav / en.wav VO
  python3 scripts/daily.py specs/2026-12-06.json --preview          # contact sheets only (fast check)
Outputs: work/out/<date>/  (videos, posters, captions.md, threads.md, plan.md, check sheets)
"""
import sys, os, json, subprocess, datetime
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lux import render_scene, render_frame, OUT as TMP, Image, ROOT
from posters import render_poster
import pickmusic
import plan as planmod

CREDIT = {'bm': 'Muzik: "%s" oleh %s (Pixabay)', 'en': 'Music: "%s" by %s (Pixabay)'}
TRACKS = {t['name']: t for t in json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'music', 'tracks.json')))}
END = {'bm': ['end', 3.6, {'theme': 'dark', 'lang': 'bm'}], 'en': ['end', 3.6, {'theme': 'dark', 'lang': 'en'}]}
VO_LEAD, VO_TAIL = 0.35, 0.9          # silence before the VO starts / after it ends (seconds)
MUSIC_UNDER_VO = 0.16                 # music gain while the VO plays (about -16 dB)
CLIP_LEAD, CLIP_TAIL = 0.25, 0.45    # per-scene VO: gap before the clip starts / after it ends


def wav_dur(p):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))


def scenes(lang, spec, vo_dur=None, clips=None):
    sc = [list(s) for s in spec[lang]['video']]
    if not sc or sc[-1][0] != 'end': sc.append(list(END[lang]))
    if clips:                                   # one VO clip per scene: each scene lasts at least its clip
        for s, c in zip(sc, clips):
            if c: s[1] = round(max(s[1], CLIP_LEAD + wav_dur(c) + CLIP_TAIL), 2)
        return sc
    if vo_dur:
        need = VO_LEAD + vo_dur + VO_TAIL
        body = sum(d for k, d, _ in sc if k != 'end'); end = sum(d for k, d, _ in sc if k == 'end')
        if body + end < need:                     # stretch the content scenes so the VO fits before the video ends
            f = (need - end) / body
            for s in sc:
                if s[0] != 'end':
                    s[1] = round(s[1] * f, 2)
                    kw = s[2]
                    if s[0] == 'device' and 'sd' in kw: kw['sd'] = round(kw['sd'] * f, 2); kw['st'] = round(kw.get('st', 0) * f, 2)
                    for ln in kw.get('lines', []):
                        if len(ln) > 3 and isinstance(ln[3], (int, float)): ln[3] = round(ln[3] * f, 2)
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


def mix(sil, music, vo, out, sc=None, clips=None):
    """Video + music, with the VO on top and the music ducked under it."""
    if clips and any(clips):
        t = 0; ins = []; spans = []
        for (k, d, kw), c in zip(sc, clips):
            if c:
                st = t + CLIP_LEAD; ins.append((c, st)); spans.append((st - 0.15, st + wav_dur(c) + 0.2))
            t += d
        cond = '+'.join('between(t,%.2f,%.2f)' % sp for sp in spans)
        fc = "[1:a]volume='if(gt(%s,0),%.3f,1)':eval=frame[m];" % (cond, MUSIC_UNDER_VO)
        for i, (c, st) in enumerate(ins):
            ms = int(st * 1000); fc += '[%d:a]aresample=48000,adelay=%d|%d[v%d];' % (i + 2, ms, ms, i)
        fc += '[m]' + ''.join('[v%d]' % i for i in range(len(ins))) + 'amix=inputs=%d:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]' % (len(ins) + 1)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', sil, '-i', music]
        for c, _ in ins: cmd += ['-i', c]
        cmd += ['-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', out]
        subprocess.run(cmd, check=True); return
    if not vo:
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', sil, '-i', music, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
               '-c:a', 'aac', '-b:a', '256k', '-shortest', out]
    else:
        d = wav_dur(vo); ms = int(VO_LEAD * 1000); t1 = VO_LEAD + d
        duck = "volume='if(between(t,%.2f,%.2f),%.3f,1)':eval=frame" % (VO_LEAD - 0.2, t1 + 0.3, MUSIC_UNDER_VO)
        fc = ('[1:a]%s[m];[2:a]aresample=48000,adelay=%d|%d,volume=1.0[v];'
              '[m][v]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5[a]') % (duck, ms, ms)
        cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-i', sil, '-i', music, '-i', vo, '-filter_complex', fc,
               '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-shortest', out]
    subprocess.run(cmd, check=True)


def main():
    spec = json.load(open(sys.argv[1])); preview = '--preview' in sys.argv
    vodir = sys.argv[sys.argv.index('--vo') + 1] if '--vo' in sys.argv else None
    date, slug = spec['date'], spec['slug']
    out = os.path.join(ROOT, 'work', 'out', date); os.makedirs(out, exist_ok=True)
    vo = {l: (os.path.join(vodir, l + '.wav') if vodir and os.path.exists(os.path.join(vodir, l + '.wav')) else None) for l in ('bm', 'en')}
    clips = {}
    for l in ('bm', 'en'):
        n = len(spec[l]['video']) + (0 if spec[l]['video'] and spec[l]['video'][-1][0] == 'end' else 1)
        cs = [os.path.join(vodir, '%s_%02d.wav' % (l, i)) if vodir else None for i in range(1, n + 1)]
        cs = [c if c and os.path.exists(c) else None for c in cs]
        clips[l] = cs if any(cs) else None
        if clips[l]: vo[l] = 'clips'
    sc_all = {l: scenes(l, spec, wav_dur(vo[l]) if vo[l] and vo[l] != 'clips' else None, clips[l]) for l in ('bm', 'en')}
    jobs = []
    for lang in ('bm', 'en'):
        sc = sc_all[lang]
        sheet(sc, os.path.join(out, 'check-video-%s.jpg' % lang))
        render_poster(spec[lang]['poster'], os.path.join(out, 'KajiStat-%s-%s-%s.png' % (lang.upper(), date, slug)))
        for i, (k, d, kw) in enumerate(sc): jobs.append(('%s%s' % (lang, date.replace('-', '')), i, k, d, kw))
    planmod.write(spec, out)
    if preview:
        print('preview written to', out); return
    with Pool(min(8, os.cpu_count() or 2)) as p:
        list(p.imap_unordered(_job, jobs))
    track = spec['music']['track']; var = int(spec['music'].get('variant', 0))
    a = pickmusic.analyse(track)
    caps = ['# KajiStat daily content — %s\n\nConcept: %s\n' % (date, spec.get('concept', ''))]
    for lang in ('bm', 'en'):
        sc = sc_all[lang]; dur = sum(d for _, d, _ in sc); vid = '%s%s' % (lang, date.replace('-', ''))
        st = pickmusic.best_starts(a, dur, k=6); start = st[var % len(st)]
        wav = TMP + vid + '.wav'; pickmusic.render(track, start, dur, wav)
        lst = TMP + vid + '_list.txt'
        open(lst, 'w').write(''.join("file '%s_%02d.mp4'\n" % (vid, i) for i in range(len(sc))))
        sil = TMP + vid + '_sil.mp4'
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', sil], check=True)
        mp4 = os.path.join(out, 'KajiStat-%s-%s-%s.mp4' % (lang.upper(), date, slug))
        mix(sil, wav, vo[lang] if vo[lang] != 'clips' else None, mp4, sc, clips[lang])
        L = spec[lang]
        vo_note = ('\n' + ('Suara: SuaraMelayu AI (suara AI)' if lang == 'bm' else 'Voice: SuaraMelayu AI (AI voice)')) if vo[lang] else ''
        caps.append('\n## %s\n\n### Video caption\n```\n%s\n%s%s\n%s\n```\n\n### Photo caption\n```\n%s\n%s\n```\n' % (
            'Bahasa Melayu' if lang == 'bm' else 'English', L['caption_video'].strip(), CREDIT[lang] % (track, TRACKS.get(track, {}).get('artist', 'Pixabay')),
            vo_note, L.get('hashtags', '#KajiStatAI'), L['caption_poster'].strip(), L.get('hashtags', '#KajiStatAI')))
        print(mp4, round(dur, 1), 's  music', track, round(float(start), 1), ' VO' if vo[lang] else '')
    open(os.path.join(out, 'captions.md'), 'w').write(''.join(caps))
    th = spec.get('threads')
    if th:
        posts = th['posts']; n = len(posts)
        body = '\n\n'.join('%d/%d\n%s' % (i + 1, n, p.strip()) for i, p in enumerate(posts))
        open(os.path.join(out, 'threads.md'), 'w').write('# Threads chain — %s (%s)\n\n```\n%s\n```\n' % (date, th.get('lang', 'bm').upper(), body))
    print('DONE', out)


if __name__ == '__main__':
    main()
