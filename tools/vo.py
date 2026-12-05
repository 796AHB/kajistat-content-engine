#!/usr/bin/env python3
"""Generate a KajiStat voice-over with SuaraMelayu AI and save it as WAV (run on the owner's Mac).

Usage: python3 vo.py <out.wav> <voiceName> <emotion> <speed> <text...>
Example: python3 vo.py 2026-12-07-bm.wav Kore santai 1.0 "Bab 4 kau masih kosong?"
"""
import base64, json, sys, struct, urllib.request

API = "https://suaramelayu-ai-android-tts-pintar-emosi-383342218921.asia-southeast1.run.app/api/synthesize-speech"


def wav_from_pcm(pcm, rate=24000):
    hdr = b"RIFF" + struct.pack("<I", 36 + len(pcm)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
    return hdr + b"data" + struct.pack("<I", len(pcm)) + pcm


def main():
    out, voice, emotion, speed = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4])
    text = " ".join(sys.argv[5:])
    body = json.dumps({"text": text, "voiceName": voice, "emotion": emotion, "emotionIntensity": 75,
                       "pitchOffset": 0, "speed": speed}).encode()
    req = urllib.request.Request(API, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        j = json.load(r)
    if not j.get("success"):
        sys.exit("FAILED: " + json.dumps({k: v for k, v in j.items() if k != "audioBase64"})[:300])
    raw = base64.b64decode(j["audioBase64"])
    data = raw if raw[:4] == b"RIFF" else wav_from_pcm(raw)
    open(out, "wb").write(data)
    print("OK", out, j.get("mimeType", ""), len(data), "bytes")


if __name__ == "__main__":
    main()
