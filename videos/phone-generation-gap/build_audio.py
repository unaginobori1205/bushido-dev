"""台本(script.json)からナレーション音声とタイムライン(timeline.json)を作る。

使い方: python3 build_audio.py <htsvoiceファイル> <作業ディレクトリ>
"""
import json
import subprocess
import sys
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent
VOICE = sys.argv[1]
WORK = Path(sys.argv[2])
WORK.mkdir(parents=True, exist_ok=True)
DIC = "/var/lib/mecab/dic/open-jtalk/naist-jdic"

INTRO = 1.0        # 冒頭の無音
LINE_GAP = 0.45    # 同じシーン内のセリフ間
SCENE_GAP = 1.0    # シーン間
OUTRO = 3.0        # 最後の余韻
SPEED = 1.08

script = json.loads((HERE / "script.json").read_text(encoding="utf-8"))

rate = None
pcm = bytearray()


def add_silence(sec):
    pcm.extend(b"\x00\x00" * int(round(sec * rate)))


t = INTRO
timeline = {"parts": script["parts"], "scenes": [], "lines": []}
n = 0
for si, scene in enumerate(script["scenes"]):
    if si > 0:
        t += SCENE_GAP
    sc = {"id": scene["id"], "part": scene["part"], "start": t, "lines": []}
    for li, line in enumerate(scene["lines"]):
        if li > 0:
            t += LINE_GAP
        txt = WORK / f"l{n:02d}.txt"
        wav = WORK / f"l{n:02d}.wav"
        txt.write_text(line.get("tts", line["text"]), encoding="utf-8")
        subprocess.run(["open_jtalk", "-x", DIC, "-m", VOICE, "-r", str(SPEED),
                        "-ow", str(wav), str(txt)], check=True)
        with wave.open(str(wav)) as w:
            if rate is None:
                rate = w.getframerate()
                add_silence(INTRO)
            frames = w.readframes(w.getnframes())
            dur = w.getnframes() / rate
        # 直前までの無音を埋める
        cur = len(pcm) / 2 / rate
        add_silence(max(0.0, t - cur))
        pcm.extend(frames)
        timeline["lines"].append({"i": n, "scene": si, "text": line["text"],
                                  "start": round(t, 3), "end": round(t + dur, 3)})
        sc["lines"].append(n)
        t += dur
        n += 1
    sc["end"] = t
    timeline["scenes"].append(sc)

t += OUTRO
add_silence(t - len(pcm) / 2 / rate)
timeline["duration"] = round(t, 3)
with wave.open(str(WORK / "narration.wav"), "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(rate)
    w.writeframes(bytes(pcm))
(HERE / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"lines={n} duration={t:.1f}s")
