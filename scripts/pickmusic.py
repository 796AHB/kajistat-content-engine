"""Pick a strong, steady excerpt from a track, aligned to the beat grid; write wav with fades."""
import sys, subprocess, numpy as np, librosa, json

import os
MP3 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'work', 'music', 'free-music', 'mp3') + '/'


def analyse(name):
    y, sr = librosa.load(MP3 + name + '.mp3', sr=22050, mono=True)
    tempo, beats = librosa.beat.beat_track(y=y, sr=sr)
    bt = librosa.frames_to_time(beats, sr=sr)
    hop = 512
    rms = librosa.feature.rms(y=y, hop_length=hop)[0]
    tr = librosa.frames_to_time(np.arange(len(rms)), sr=sr, hop_length=hop)
    return dict(bt=bt, rms=rms, tr=tr, dur=len(y) / sr)


def best_starts(a, dur, k=6, min_start=4.0):
    bt, rms, tr = a['bt'], a['rms'], a['tr']
    cands = []
    for i in range(0, len(bt), 4):  # bar-ish boundaries
        s = bt[i]
        if s < min_start or s + dur + 1 > a['dur']: continue
        m = (tr >= s) & (tr < s + dur)
        seg = rms[m]
        if len(seg) < 10: continue
        head = rms[(tr >= s) & (tr < s + 1.5)].mean()
        score = seg.mean() * 1.0 - seg.std() * 0.8 + head * 0.4
        cands.append((score, s))
    cands.sort(reverse=True)
    picked = []
    for sc, s in cands:
        if all(abs(s - p) > dur for p in picked): picked.append(s)
        if len(picked) >= k: break
    return picked


def render(name, start, dur, out):
    dur = float(dur)
    fo = 1.6
    af = 'afade=t=in:st=0:d=0.25,afade=t=out:st=%.2f:d=%.2f,loudnorm=I=-16:TP=-1.5' % (dur - fo, fo)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', '%.3f' % start, '-t', '%.3f' % dur, '-i', MP3 + name + '.mp3',
                    '-af', af, '-ar', '44100', '-ac', '2', out], check=True)


