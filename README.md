# H 树与时钟偏斜 · Clock skew in an H-tree

公开课程：[中文](https://fanqinzeng.github.io/eda-cts-lesson04/) · [English](https://fanqinzeng.github.io/eda-cts-lesson04/?lang=en) · [发布验收](docs/qa/deployment.json)

A bilingual, buildless clock-tree synthesis lesson for [issue #50](https://github.com/yongfu-li/eda-learning/issues/50). Construct a recursive H on a 12 × 8 chip, follow individual sink routes, and compare delay and skew. Includes six explained exercises, a standalone reading room, editable CPython in a Worker, and two localized 1080p narrated films with chapters, captions and transcripts.

## 本地学习 / Local preview

Run from this repository:

```sh
python3 scripts/serve.py --port 8194
```

Open http://127.0.0.1:8194/ or http://127.0.0.1:8194/?lang=en . The Python lab loads its bundled runtime when opened. No external runtime CDN is required.

## Reproduce the results

```sh
node --test tests/*.test.mjs
node scripts/export-data.mjs
python3 scripts/build-python.py
python3 scripts/build_reading.py
python3 scripts/check-site.py
python3 scripts/check-transfer.py
```

The extended film compares shortest independent HV journeys with a two-level H on the same sixteen sinks. The former has four arrivals each at 2.5, 4.5, 5.5 and 7.5; the H has sixteen at 7.5. Peak latency stays fixed, skew falls from 5 to zero and mean path length grows from 5 to 7.5. A six-sink irregular case, aspect-ratio control, source displacement and delay scaling test the assumptions. See [film design and evidence map](docs/video-depth-design.md).

The JS engine constructs the whole parent-indexed tree. The Python reference descends a separate sequence of rectangles for each sink. The tests compare every path vertex, length, arrival and skew across 144 deterministic cases, plus geometry, identity, translation, scaling and degenerate boundaries. For the regular first H the four paths have length 5. For two levels the sixteen regular paths have length 7.5. Moving D to (10,7) at depth one adds 2 to its arrival at unit wire delay.

See [model audit](docs/research/source-semantics.md), [fixture data](site/downloads/examples.json), [regional comparison code](site/downloads/reference.py), and [skill version proof](docs/skill-transfer.json).

## Film production and checks

The production dependencies require a Python environment with packages in requirements-media.txt. Speech clips in video/audio are already cached. Regenerating changed speech requires the Edge TTS service.

```sh
python -m pip install -r requirements-media.txt
node scripts/export-data.mjs
python scripts/speech.py
python scripts/render-film.py --stills
python scripts/render-film.py --sample
python scripts/render-film.py --lang zh
python scripts/render-film.py --lang en
python scripts/build_reading.py
python scripts/verify-media.py
```

For browser verification, install Playwright for Python, start the preview server and run the following with a locally installed Chromium-family executable.

```sh
python scripts/check-browser.py --url http://127.0.0.1:8194/ --browser /path/to/chromium
```

Browser and media evidence are in docs/qa. The numerical delay model excludes buffers, electrical loading and obstacles. The model reconstruction and upstream differences are documented in both sets of lesson notes. Automatic audio and layout checks do not include full human listening or physical-device testing. See [licenses and attribution](THIRD_PARTY_NOTICES.md).

本轮算法深讲版：16 个场景、48 个配对讲解单元；每种语言约 7.03 分钟。同步伪代码、数值对照与多角度案例见 [视频教学设计](docs/video-depth-design.md)。
