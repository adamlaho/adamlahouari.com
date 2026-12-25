# Videos of the explained papers

One folder per video, named after the post in `app/explained/`. A film is one page, `film.html`, whose
`shot(t)` draws the frame at time `t` as a JPEG; the voice sets the timing.

1. `tts.py`: the script (scene, spoken text, caption). Writes `voice.wav` and `t.json`. Needs `pip install kokoro-onnx soundfile`
   and, next to it, `kokoro-v1.0.int8.onnx` as `k.onnx` and `voices-v1.0.bin` as `v.bin` from the kokoro-onnx releases on GitHub.
2. Copy the fonts from `node_modules/@fontsource-variable` as `archivo.woff2`, `archivo-ext.woff2` (both `wdth-normal`) and
   `mono.woff2`, then serve the folder: `python3 -m http.server 8123`.
3. `node still.mjs` draws a few stills to look at. `node film.mjs 0` and `node film.mjs 1` film the two halves.
4. Join the halves with ffmpeg, add `voice.wav`, and save as `public/explained/<slug>.mp4` with a `<slug>.jpg` frame.

Every number on screen must come from the paper. Pictures that are not data say so.
