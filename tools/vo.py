#!/usr/bin/env python3
"""Generate a KajiStat voice-over with SuaraMelayu AI and save it as WAV (run on the owner's Mac).

Usage: python3 vo.py --spec specs/<date>.json <outdir>   (one clip per scene)
       python3 vo.py <out.wav> <voiceName> <emotion> <speed> <text...>
Example: python3 vo.py 2026-12-07-bm.wav Kore santai 1.0 "Bab 4 kau masih kosong?"
"""
import base64, json, sys, struct, urllib.request

API = "https://suaramelayu-ai-android-tts-pintar-emosi-383342218921.asia-southeast1.run.app/api/synthesize-speech"


def wav_from_pcm(pcm, rate=24000):
    hdr = b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
    return hdr + b"data" + struct.pack("<I", len(pcm)) + pcm


def synth(text, voice, emotion, speed, tries=6):
    import time, urllib.error
    for k in range(tries):
        try:
            return _synth(text, voice, emotion, speed)
        except urllib.error.HTTPError:
            if k == tries - 1: raise
            time.sleep(15 * (k + 1))


def _synth(text, voice, emotion, speed):
    body = json.dumps({"text": text, "voiceName": voice, "emotion": emotion, "emotionIntensity": 75,
                       "pitchOffset": 0, "speed": speed}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        j = json.load(r)
    if not j.get("success"):
        raise SystemExit("FAILED: " + json.dumps({k: v for k, v in j.items() if k != "audioBase64"})[:300])
    raw = base64.b64decode(j["audioBase64"])
    return raw if raw[:4] == b"RIFF" else wav_from_pcm(raw)


def from_spec(spec_path, outdir):
    """One clip per scene: spec["vo"]["bm"] = [line for scene 1, scene 2, ..., end card]. Writes bm_01.wav ..."""
    import os
    spec = json.load(open(spec_path)); os.makedirs(outdir, exist_ok=True)
    cfg = spec.get("vo_voice", {}); voice = cfg.get("name", "Kore"); emo = cfg.get("emotion", "santai"); spd = float(cfg.get("speed", 1.0))
    for lang, lines in spec.get("vo", {}).items():
        if isinstance(lines, str): lines = [lines]
        for i, t in enumerate(lines, 1):
            p = os.path.join(outdir, "%s_%02d.wav" % (lang, i))
            if os.path.exists(p) and os.path.getsize(p) > 1000: print("SKIP", p); continue
            import time; time.sleep(12)
            data = synth(t.replace("'", ""), voice, emo, spd)
            open(p, "wb").write(data); print("OK", p)


def main():
    if sys.argv[1] == "--spec":
        return from_spec(sys.argv[2], sys.argv[3])
    out, voice, emotion, speed = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
    data = synth(" ".join(sys.argv[5:]), voice, emotion, speed)
    open(out, "wb").write(data)
    print("OK", out, len(data), "bytes")


if __name__ == "__main__":
    main()
