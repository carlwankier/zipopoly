#!/usr/bin/env python3
"""Pre-record the Zipopoly announcers with Piper neural voices.

Reads the line catalog embedded in index.html (<script id="annlines">), the player list (ROSTER + Taft +
voice/names.json) and writes, for each announcer (0 = Chip Bounce, 1 = Coach Rally):
  voice/<who>/common.mp3 + common.json      lines with no player name
  voice/<who>/<Name>.mp3 + <Name>.json      every line that mentions that player
  voice/index.json                          which packs exist
Each .json maps fnv1a(text) -> [start_seconds, duration_seconds] inside its .mp3.
The game hashes the exact caption text and plays the clip if it was pre-recorded.

Setup (once):
  pip install --break-system-packages piper-tts
  curl -L -o ryan.tgz https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-ryan-high.tar.gz
  curl -L -o libritts.tgz https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-en-us-libritts-high.tar.gz
  (untar both into VOICE_DIR)
Usage:
  python3 tools/announcer_build.py [--voices /tmp/voices] [--only Name1,Name2]
  --only rebuilds just those players' packs (plus common if 'common' is listed).
Voices: Ryan (CC BY-NC-SA 4.0) and LibriTTS speaker 42 (CC BY 4.0), via Piper (MIT).
"""
import argparse, io, json, os, re, subprocess, sys, wave
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 22050
GAP = 0.3  # seconds of silence between clips in a pack


def fnv(t):
    h = 0x811C9DC5
    for b in t.encode('utf-8'):
        h ^= b
        h = (h * 0x01000193) & 0xFFFFFFFF
    return format(h, '08x')


def load_catalog():
    s = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r'<script id="annlines" type="application/json">(.*?)</script>', s, re.S)
    cat = json.loads(m.group(1))
    roster = re.findall(r"\['([A-Za-z]+)',\d+,'[A-Z]+'\]", s[s.index('const ROSTER='):s.index('const ROSTER=') + 3000])
    return cat, roster


def expand(cat, names, data):
    """-> {who: {pack: set(texts)}}"""
    out = {0: {}, 1: {}}
    add = lambda who, pack, t: out[who].setdefault(pack, set()).add(t)
    for key, (who, variants) in cat.items():
        if isinstance(variants, dict):  # fixed per-player lines
            for n, t in variants.items():
                if n in names:
                    add(who, n, t)
            continue
        for v in variants:
            nums = '{A}' in v or '{B}' in v
            if '{N}' in v:
                for n in names:
                    d = data.get(n, {})
                    if '{S}' in v and not d.get('S'):
                        continue
                    if '{P}' in v and not d.get('P'):
                        continue
                    add(who, n, v.replace('{N}', n).replace('{S}', d.get('S', '')).replace('{P}', d.get('P', '')))
            elif '{P}' in v:  # power line without a name, still per player
                for n in names:
                    if data.get(n, {}).get('P'):
                        add(who, n, v.replace('{P}', data[n]['P']))
            elif nums:
                for a in range(10):
                    for b in range(10):
                        if '{B}' in v and (a > 7 or b > 7):
                            continue
                        if '{B}' not in v and b:
                            continue
                        add(who, 'common', v.replace('{A}', str(a)).replace('{B}', str(b)))
            else:
                add(who, 'common', v)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--voices', default='/tmp/voices')
    ap.add_argument('--only', default='')
    a = ap.parse_args()
    from piper import PiperVoice
    from piper.config import SynthesisConfig
    cat, roster = load_catalog()
    data = json.load(open(os.path.join(ROOT, 'voice', 'names.json')))
    names = sorted(set(roster) | set(data) | {'Taft'})
    packs = expand(cat, names, data)
    only = set(x for x in a.only.split(',') if x)
    V = [
        (PiperVoice.load(os.path.join(a.voices, 'ryan-high', 'en-us-ryan-high.onnx')), SynthesisConfig(length_scale=.9, noise_scale=.72, noise_w_scale=.9)),
        (PiperVoice.load(os.path.join(a.voices, 'libritts-high', 'en-us-libritts-high.onnx')), SynthesisConfig(speaker_id=42, length_scale=.97, noise_scale=.7, noise_w_scale=.85)),
    ]
    index = {'0': [], '1': []}
    for who in (0, 1):
        vo, cfg = V[who]
        d = os.path.join(ROOT, 'voice', str(who))
        os.makedirs(d, exist_ok=True)
        for pack, texts in sorted(packs[who].items()):
            index[str(who)].append(pack)
            if only and pack not in only:
                continue
            pcm, mp, t = [], {}, 0.0
            for text in sorted(texts):
                b = io.BytesIO()
                with wave.open(b, 'wb') as w:
                    vo.synthesize_wav(text, w, syn_config=cfg)
                b.seek(0)
                w = wave.open(b)
                x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
                # trim leading/trailing near-silence
                nz = np.where(np.abs(x) > 300)[0]
                if len(nz):
                    x = x[max(0, nz[0] - 400):min(len(x), nz[-1] + 1200)]
                dur = len(x) / SR
                mp[fnv(text)] = [round(t, 3), round(dur, 3)]
                pcm.append(x)
                pcm.append(np.zeros(int(GAP * SR), dtype=np.int16))
                t += dur + GAP
            allpcm = np.concatenate(pcm)
            wav = os.path.join('/tmp', f'ann_{who}_{pack}.wav')
            with wave.open(wav, 'wb') as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(allpcm.tobytes())
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', wav, '-ac', '1', '-ar', '22050', '-c:a', 'libmp3lame', '-b:a', '40k', os.path.join(d, pack + '.mp3')], check=True)
            json.dump(mp, open(os.path.join(d, pack + '.json'), 'w'), separators=(',', ':'))
            print(who, pack, len(texts), 'lines', round(t), 's', flush=True)
    json.dump(index, open(os.path.join(ROOT, 'voice', 'index.json'), 'w'))


if __name__ == '__main__':
    main()
