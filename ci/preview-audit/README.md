# VDCode 0.1 · 运行时与依赖核查 / #105

This is an evidence tool for [owner preview #106](https://github.com/114qq/VisualData/pull/106) at [8eb563e](https://github.com/114qq/VisualData/commit/8eb563ed7c25863f60308fb816634cf9015d2405). The app and preview archives remain unchanged. These software checks establish byte matches and observed publisher signatures. Redistribution and owner acceptance are open.

## 结论与交接

- Windows 和 Web 两个发行引擎各自报告 Godot 4.6.3、相同源版本、99 项归属和 19 份许可文本。按 [#106 的清单格式](https://github.com/114qq/VisualData/blob/8eb563ed7c25863f60308fb816634cf9015d2405/ci/desktop-interop/notices.gd) 重建的 121,717 字节与各自的 GODOT-NOTICES.txt 一致。引擎内置清单可能覆盖额外平台，不能据此推断每个库都被链接。
- Windows 中 101 个 EXE、DLL 与 PYD 分别列于 [逐文件报告](evidence/runtime-evidence.json)。其中 2 个匹配本地 Godot 模板，54 个匹配上游归档，44 个有有效的微软发布者签名。项目生成的 vdcode-codec.exe 保持单列。另已核对 Python 许可和 26 个依赖声明文件。
- 当前 OpenCV 视频插件占 41,171,968 字节，约 39.3 MiB。完整和省略该文件的两个临时副本，在 4 个输入及 7 个拒绝场景下结果相同。此值是解压后文件大小差值。未测量发行压缩包的体积变化。详见[原始记录](evidence/video.json)。
- 优先建议为后续候选单独验证只去除这一视频插件的打包配置，重跑全部 Windows UI、文件、剪贴板、Linux 和 Web 互读。当前原包和格式不变。仍需审核原生库、生成的启动器及贡献者的分发条件。

## Reproduce on Windows

Use a fresh worktree, Python 3.11 or 3.10, PowerShell 7, Chrome and a trusted isolated Python environment. Download the original [owner ZIP](https://github.com/114qq/VisualData/actions/runs/52523574858/artifacts/18146061902) as owner.zip and [Chromium evidence ZIP](https://github.com/114qq/VisualData/actions/runs/52523574858/artifacts/18146052174) as chromium.zip before expiry. If these Actions links expire, use preserved copies with the exact recorded hashes. A rebuilt candidate requires a separate review. Only run the pinned owner binaries you trust.

~~~powershell
python -m pip install playwright==1.66.1
python -B ci/preview-audit/test_audit.py -v
python -B ci/preview-audit/references.py inputs
python -B ci/preview-audit/audit.py owner.zip inputs evidence --godot inputs/Godot_v4.6.3-stable_win64_console.exe --chrome
python -B ci/preview-audit/compare_video.py owner.zip chromium.zip evidence/video.json
~~~

The reference download is about 1.42 GB. Allow additional space for the two owner inputs, editor and temporary copies. Wheels are compared as data. The workflow checks every reference against [references.json](references.json). It downloads the full Godot export archive, verifies its publisher-listed SHA-256 and compares both Windows executables, Web WASM, engine JS and two audio worklets with the release members. The optional `--installed DIRECTORY` mode uses two local Windows templates and web_nothreads_release.zip instead. The [checked-in run](evidence/manifest.json) used that local comparison mode. The full archive mode has its own Actions log and evidence.

The probe uses a disposable PCK with the actual release engines. It does not load the owner's PCK, edit the ZIP or start the user's workspace. Chrome loads a minimal page on an ephemeral loopback port. It checks for script errors and a clean engine exit. This covers the runtime license database. The product UI and PNG interchange have separate [acceptance evidence](https://github.com/114qq/VisualData/issues/105#issuecomment-8188405392).

## Scope and remaining work

| Evidence | Observation | Follow-up |
| --- | --- | --- |
| CPython 3.11.9 Windows embed | 23 native matches including Python, libffi, libssl, libcrypto and Visual C++ files. Python license matches. | Check exact third-party notice coverage including [OpenSSL 3.0.13](https://github.com/openssl/openssl/blob/openssl-3.0.13/LICENSE.txt) and Microsoft runtime terms. |
| NumPy 2.4.6, Pillow 13.0.0, OpenCV headless 5.1.0.95 | 21, 8 and 2 native matches. Supplied notice bytes compared separately. | Reconcile OpenBLAS/GCC, image libraries and FFmpeg build options, source and relinking obligations for the exact distributed binaries. |
| Windows UCRT | 43 API-set DLLs and ucrtbase.dll passed local Authenticode inspection. | Verify the actual packaging and redistribution basis. A valid signature alone does not resolve this. |
| Generated application | The codec executable is bound to the original ZIP. Its launcher and frozen Python modules are project build output. | Review the [build specification](https://github.com/114qq/VisualData/blob/8eb563ed7c25863f60308fb816634cf9015d2405/packaging/vdcode-codec.spec), PyInstaller terms, module provenance and contributor rights. |

The video comparison uses two new temporary directories. Only one specified DLL is omitted at copy time. The commands run with the system directory on PATH. The [same-run Web images](https://github.com/114qq/VisualData/actions/runs/52523574858/artifacts/18146052174) and [fixture definitions](https://github.com/114qq/VisualData/blob/8eb563ed7c25863f60308fb816634cf9015d2405/web/browser_test.py) cover empty, 7-byte binary, 31-byte UTF-8 with BOM and mixed line endings, and 3,313-byte payloads. Compare PNG bytes, local and Web recovery, and exact diagnostics with no output on rejection. The test covers those CLI paths only. It cannot establish lack of loader fallback on every system or make an upstream licensing obligation disappear.

## Review sources

- Godot [Engine notice APIs](https://docs.godotengine.org/en/4.6/classes/class_engine.html), [Web shell callbacks](https://docs.godotengine.org/en/4.6/tutorials/platform/web/html5_shell_classref.html), [license guidance](https://docs.godotengine.org/en/4.6/about/complying_with_licenses.html) and [release asset metadata](https://api.github.com/repos/godotengine/godot-builds/releases/tags/4.6.3-stable).
- [Python 3.11.9 release](https://www.python.org/downloads/release/python-3119/) and [PyPI metadata](https://docs.pypi.org/api/json/) for [NumPy](https://pypi.org/pypi/numpy/2.4.6/json), [OpenCV](https://pypi.org/pypi/opencv-python-headless/5.1.0.95/json), [Pillow](https://pypi.org/pypi/pillow/13.0.0/json) and [setuptools](https://pypi.org/pypi/setuptools/65.5.0/json). The CPython ZIP digest was computed on the HTTPS download. Record this distinction when reviewing provenance.
- [Microsoft signature checks](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/get-authenticodesignature), [UCRT deployment](https://learn.microsoft.com/en-us/cpp/windows/universal-crt-deployment), [OpenCV Python builds](https://github.com/opencv/opencv-python), [FFmpeg considerations](https://ffmpeg.org/legal.html) and [PyInstaller license](https://pyinstaller.org/en/stable/license.html).

This handoff is engineering evidence only. #100 still requires a distribution decision. #105 still requires owner testing.
