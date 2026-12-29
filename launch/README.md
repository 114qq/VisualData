# VDCode preview site · #101

The site is independent of the Windows and Web deliverables. It has 14 plain HTML pages, local images, a stylesheet and a small expiry check on the download pages. It contains no app runtime, upload interface or external embeds. No deployment step is included.

## 本地预览 / Local preview

Use Python 3.10 or later at the repository root. Pick a fresh output folder. The loopback server is only for the information site. The Web app has its own build and origin.

```sh
python -B launch/build.py preview-101
python -m http.server 8101 --bind 127.0.0.1 --directory preview-101
```

- [中文版](http://127.0.0.1:8101/index.html) · [English](http://127.0.0.1:8101/en/index.html)
- Preview screenshots for [desktop](evidence/zh-CN-1360.png) and [mobile width](evidence/en-390.png).
- Edit matching HTML fragments under `content/zh-CN` and `content/en`. The shell and metadata come from `layout.html` and `builds.json`. Keep both locales aligned and test anchors after editing.
- The brand SVG comes from [Web #98](https://github.com/114qq/VisualData/blob/446bb9a949608b662f8ea1a8798b6ebacb613f96/web/godot/brand.svg). The sample card and four screenshots were generated with that hosted export. `hello.txt` is exactly 14 bytes. No external fonts or templates.
- An empty or disabled JavaScript runtime leaves links to Actions runs. With scripting, the browser clock enables the ZIP links until the scheduled expiry. Early removals and wrong clocks cannot be detected locally. Before sharing, use the authenticated repository to recheck availability, run IDs, SHA, expiry and archive digests. Replace stale entries and repeat the checks. An artifact is temporary and may require GitHub sign-in.

## Integrated owner preview · #105

Standalone builds display “Preview manifest pending” until supplied with a verified manifest. Follow [the integration handoff](../ci/preview/HANDOFF.md) to fetch both same-run packages and generate `inbox/builds.json`. For testing, render into a new folder using `python -B launch/build.py preview-105 --manifest inbox/builds.json`. The accepted package contains that manifest in Guide. Keep historical #101 evidence separate.

## Software checks

Install Playwright in an isolated Python environment. The recorded run used Playwright 1.66.1, locally installed Chrome and Playwright Firefox and WebKit. Use new results directories on repeats.

```sh
python -B launch/check.py preview-105 results-chrome chromium --chrome
python -B launch/check.py preview-105 results-firefox firefox
python -B launch/check.py preview-105 results-webkit webkit
```

Use the same integrated checkout as the two packages and the codec in the extracted Windows folder. Replace the uppercase paths.

```sh
python -B launch/verify_preview.py --source . --manifest inbox/builds.json --windows WINDOWS_ZIP --web WEB_ZIP --codec EXTRACTED_CODEC --output doc-test
python -B launch/evidence/guide_test.py doc-test/export launch/assets
```

Compare the captured PNGs with `assets/` before replacing any example. Never substitute a screenshot for the carrier. See [handoff and link checks](HANDOFF.md) and [manifest](manifest.json) for observed results and limitations.
