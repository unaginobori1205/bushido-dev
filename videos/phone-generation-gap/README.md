# 電話、かける？かけない？ 昭和と令和の「礼儀」のちがい

16:9 / 約2分20秒のショート動画（ナレーション＋同文字幕）。

- 完成動画: `phone-showa-reiwa.mp4`
- 台本: `script.json`（`text` = 字幕、`tts` = 読み上げ用のよみ）
- 画面デザイン: `index.html`（時刻 t を渡すと1コマを描く）
- 音声とタイムライン: `build_audio.py` → `timeline.json`
- 書き出し: `render.js`（Playwright で1コマずつ撮影し ffmpeg で MP4 化）

## 作り直し方

```bash
# フォント (M PLUS Rounded 1c, OFL) を fonts/ に置く
for w in Medium Bold ExtraBold Black; do curl -sfL -o fonts/MPLUSRounded1c-$w.ttf https://raw.githubusercontent.com/google/fonts/main/ofl/mplusrounded1c/MPLUSRounded1c-$w.ttf; done
# 音声 (Open JTalk + MMDAgent の "Mei" 音声) とタイムライン
python3 build_audio.py <path>/mei_normal.htsvoice work
# 動画
node render.js work/narration.wav phone-showa-reiwa.mp4
```

## クレジット
- 音声合成: Open JTalk / HTS voice "Mei"（Nagoya Institute of Technology, CC BY 3.0）
- フォント: M PLUS Rounded 1c（SIL Open Font License）
