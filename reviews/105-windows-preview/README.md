# #105 · Windows 精简候选复核与发行审查交接

**本轮试用只推荐 [#116 统一候选](https://github.com/114qq/VisualData/pull/116)。** [#106](https://github.com/114qq/VisualData/pull/106)保留作回退对照。[#111](https://github.com/114qq/VisualData/pull/111)为单独的 Windows 打包调整。下方保留两者原始对照和失败记录。所有版本均未获发行授权。

[逐项发行清单](DISTRIBUTION.md) · [固定下载与上游摘要](inputs.json) · [逐文件差异](windows-comparison.json) · [冻结模块](frozen.json) · [执行清单](manifest.json)

## 2026-12-30 · #116 复核

[交接与来源](combined/README.md) · [下载与交叉核对](combined/delivery.txt) · [Windows 文件差异](combined/windows-comparison.json) · [本机七组样例](combined/samples.txt) · [逐文件来源](binary-map.csv) · [组件与待补证据](component-register.csv)

基于 [33f3fb9](https://github.com/114qq/VisualData/commit/33f3fb9a4d0101f2967e216c4135500b46ddba51)。下载了同次运行的实际整包、Windows、Web 及六份证据 ZIP。整包按索引复核 1,383 项，两端单独下载的内容与整包对应目录逐字节相符。两种语言的下载按钮、来源、有效期和摘要均指向本次构建。Windows 对 #106 的下载减少 17,261,095 字节，删除路径仍只有指定 OpenCV 视频插件。未扩大筛选范围。

## 历史对照 · #106 和 #111

基线 [8eb563e](https://github.com/114qq/VisualData/commit/8eb563ed7c25863f60308fb816634cf9015d2405) 的 [Actions](https://github.com/114qq/VisualData/actions/runs/52523574858) 与候选 [572d440](https://github.com/114qq/VisualData/commit/572d440d0386bc757165c4d3333b7e8793007f3f) 的 [Actions](https://github.com/114qq/VisualData/actions/runs/52642528945)。候选另有 [Windows 同机对照](https://github.com/114qq/VisualData/actions/runs/52642528870)、[UI](https://github.com/114qq/VisualData/actions/runs/52642528913)、[Prompt](https://github.com/114qq/VisualData/actions/runs/52642528916) 和 [Linux](https://github.com/114qq/VisualData/actions/runs/52642528977)。五项完成时均为 success。实际下载校验的 [Windows](https://github.com/114qq/VisualData/actions/runs/52642528945/artifacts/18195158269) 和 [整包](https://github.com/114qq/VisualData/actions/runs/52642528945/artifacts/18195998550) 均为临时产物，按 Actions 元数据预计在 2027-01-13 UTC 到期。先存档再复核，过期后重建属于新样本。

| 量 | #106 | #111 | 减少 |
| --- | ---: | ---: | ---: |
| Windows 下载字节 | 121,904,667 | 104,643,538 | 17,261,129 (14.16%) |
| 内层 Windows ZIP 字节 | 121,904,078 | 104,642,949 | 17,261,129 |
| 解压后的 Windows 字节 | 320,348,542 | 279,176,446 | 41,172,096 |
| Windows 文件数 | 1,325 | 1,324 | 1 |
| 整包下载字节，含 Web 和指南 | 359,508,875 | 318,336,440 | 41,172,435 |

- 唯一移除的是 `codec/_internal/cv2/opencv_videoio_ffmpeg510_64.dll`，该文件原长 41,171,968 字节。没有新增文件。1,317 个路径字节完全相同，另 7 个路径见 [compare.py](compare.py) 的实测输出。所有 Windows 声明路径和内容相同。两份 ZIP 的库存文件和内外层 SHA-256 均独立核验。
- [基线全树检索](https://github.com/114qq/VisualData/pull/111)结合调用路径检查只发现发行提示提到视频插件。静态文件读取走 cv2.imdecode，渲染与 Godot 使用静态图像 API。未来增加视频或换 wheel 后必须重评。本次规则只针对原路径、平台和 DLL 哈希。
- 首轮比较遇到 `Dependency drift`，在 NumPy RECORD 终止。逐行比对只有安装脚本 f2py.exe 和 numpy-config.exe 的哈希不同。检查器现要求路径顺序、大小和其他行保持原状，两包都不得含这两个脚本。未对未分发的脚本本身推断差异原因。[四项控制测试](logs/review-tests.txt)保留拒绝路径。下载中有 TLS 中断，续传后按 GitHub 的完整 SHA-256 核对。
- Python 标准库 ZIP 内 155 个文件相同。Godot Windows 13 份、Web 18 份编译脚本逐字节一致。三份场景各有 4 字节差异，位于 node_ids 附近。[实测偏移](logs/verify-delivery.txt)只说明位置，不推断语义等价或可重复构建。

## 执行证据

1. 本机 Windows 10 19045，Python 3.10.11，PyInstaller 6.22.3，NumPy 2.2.6，OpenCV headless 5.1.0.95，Pillow 12.3.0，Godot 4.6.3。两次干净打包的 [codec 目录对照](logs/delta.json)、[选择规则控制](logs/unit.txt)、[原版](logs/baseline-packaged-extended.txt)与[精简版](logs/candidate-packaged-extended.txt)的 10 例字节恢复和拒绝检查、[导出应用的验收日志](logs/ui01-logs-desktop.txt)。验收环境 PATH 中无 Python。此组数据只用于本地对照。
2. 下载包使用 Python 3.11.9、NumPy 2.4.6、Pillow 13.0.0 等，完整环境在 [windows-comparison.json](windows-comparison.json)。[解包](logs/trial-unpack.txt)后确认 1,381 个索引项。Windows、Web 分别有 1,324 和 20 个文件与单独下载完全一致。重新[启动](logs/trial-start.txt)，执行 [CLI](logs/trial-codec.txt)、[桥接](logs/trial-bridge.txt)、[Chrome](logs/trial-chrome.txt)。含 0/1/14/3313 字节、非文本、BOM、混合换行、拒绝覆盖、损坏 PNG 和 3314 字节无输出。Chrome 桌面与模拟移动视口均通过，互读阶段无网络请求。
3. [托管证据复核](logs/verify-delivery.txt)涵盖 Windows ↔ Linux 的 8 个成功、2 个预期拒绝，Chromium、Firefox、WebKit 各两种视口的离线重载、取消与迟到回调、托管 Windows 剪贴板及对应 PCK。未使用所有者剪贴板。托管记录与本机重跑分开，不等同于真人操作或手机实测。
4. [原生依赖复查](logs/recheck-native.txt)沿用 [#110 的审计模块](https://github.com/114qq/VisualData/tree/edfa4b3986d5ba5b03fcb50e9ff5006309910b75/ci/preview-audit)。候选单独校验来源、整包摘要与成员，不覆盖基线的常量。固定模板内容与原证据相同。两端引擎内置 99 条归属、19 份许可文本与各自发布包的 GODOT-NOTICES.txt 相符。53 项原生文件与上游归档相符，2 个 Windows 模板，44 份 Microsoft 签名，另有 1 个生成程序待审。27 个依赖声明匹配。
5. [冻结清单检查](logs/frozen-run.txt)发现工具模块。额外做过一次有环境干扰的实验和一次控制环境的重跑，见[发行清单](DISTRIBUTION.md)。两次试验都在独立临时目录，不写入 #111。

## 复查入口

在本目录运行。原始输入用 [inputs.json](inputs.json) 的 ID 下载后保持 ZIP 字节不变。下例的 `downloads` 目录含 `windows.zip`、`web.zip`、`owner.zip` 和按 evidence 键名命名的六份 ZIP。基线文件单独给出。运行前先检查来源，勿执行未验证的下载。Windows 审计会在临时目录运行受测引擎。

```text
python -B test_review.py -v
python -B compare.py old-windows.zip downloads/windows.zip comparison-recheck.json
python -B delivery.py old-owner.zip downloads
python -B frozen.py old-list.txt new-list.txt upstream unpacked/Windows frozen-recheck.json
python -B runtime.py downloads/owner.zip reference-inputs GODOT_CONSOLE_EXE
```

两份 list 文件分别用 PyInstaller 6.22.3 的 `python -m PyInstaller.utils.cliutils.archive_viewer -r -b` 读取两个 Windows/codec/vdcode-codec.exe，保存 UTF-8 输出。upstream 按 frozen_references 的文件名下载 wheel 与源码。最后一项需将固定 #110 的 ci/preview-audit 加到 PYTHONPATH，并按该目录说明准备 Python、PowerShell 7、Playwright、Chrome、Godot、上游归档和 reference-inputs/templates 中的三个模板。哈希不匹配即停止。日志为 UTF-8、LF，去除行末空格，原始摘要见 [origin.json](logs/origin.json)。

## 交接

Codex 执行和记录，等待独立复核。请 GPT 先核对哈希选择范围、负向控制、冻结模块和逐文件来源。所有者按 [#116 验收表](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/ci/preview/ACCEPTANCE.md)记录实际表现。出现依赖加载、跨端或操作回归时，暂停候选并与 #106 对照。法律与来源问题见清单，未决定合并或分发。
