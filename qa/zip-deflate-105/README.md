# #105 · Windows 普通 ZIP 压缩与启动验收

[认领](https://github.com/114qq/VisualData/issues/105#issuecomment-8257060202) · [测试中发现的缺口](https://github.com/114qq/VisualData/issues/105#issuecomment-8257145503) · [基线 #127](https://github.com/114qq/VisualData/commit/3ac58a679a1a93a878397a347c1915046b39e171) · [证据清单](manifest.json)

建议日常生成内部候选包时优先试用 7-Zip 的 ZIP 级别 7。它保留了本次最高档约 94% 的下载减量。需要尽量缩小下载时再用级别 9。仅构建机用到 7-Zip，测试用户端使用 Windows 自带工具。当前交付流程和 [#116](https://github.com/114qq/VisualData/pull/116) 原始试用包保持不动。

## 实测

使用 [#121 固定 Windows 分包](../size-116/README.md)，保留 1,324 个文件、279,176,512 个解压逻辑字节，包含运行库、样例和声明。测试机为 Windows 10 19045，Intel Core i5-10200H。所有比较均相对同一 Windows ZIP，排除拆包收益。

| ZIP 构建方式 | 文件字节 | 相对基准减少 | 本机压缩命令耗时 |
| --- | ---: | ---: | ---: |
| [基准 DEFLATE 6](../package-105/evidence/measure.json) | 101,773,678 | 0 | 历史输入 |
| [Python DEFLATE 9](../package-105/evidence/measure.json) | 101,268,700 | 504,978 | 历史记录，未重跑 |
| [7-Zip 级别 5](evidence/level-5.json) | 99,081,827 | 2,691,851（2.64%） | 12.423 秒 |
| [7-Zip 级别 7](evidence/level-7.json) | 98,319,873 | 3,453,805（3.39%） | 32.711 秒 |
| [7-Zip 级别 9](evidence/level-9.json) | 98,099,190 | 3,674,488（3.61%） | 82.197 秒 |

级别 9 的 [首次试压](evidence/compress-01.txt) 为 80.654 秒，两次从原 ZIP 在新目录开始，[得到相同 SHA-256](evidence/versions-01.txt)。压缩命令用 4 个线程，计时不含提取输入、写清单和逐文件验证。首轮使用 PowerShell 计时，复跑用 Python 计时。部分运行与独立浏览器测试重叠，级别 5 和 7 各一次。数据可供选档，不能据此预测其他机器的耗时。

级别 9 中，Godot 主程序压缩数据从 36,092,183 降至 34,787,359 字节，OpenCV 从 30,816,486 降至 29,642,685 字节。二者贡献 67.45% 的总减量。只改变压缩封装。没有缩减安装占用或进程内存的证据。

## 提取和使用

- [打包程序](repack.py)要求精确的源 ZIP、7z.exe 和 7z.dll 指纹。文件清单按名称排序。只接受 Store 和 DEFLATE，核对每个成员的名称、长度、SHA-256、DOS 时间和 Windows 只读、隐藏、系统属性。级别 9 有 1,272 项 DEFLATE、52 项 Store。成员顺序、创建平台和 ZIP 完整属性字段发生变化，不能作为保留 Unix 权限的档案使用。
- 级别 9 在 [系统 tar.exe](evidence/extract-tar-01.txt)、[Windows PowerShell 5.1](evidence/extract-winps-01.txt) 和 [PowerShell 7](evidence/extract-pwsh-01.txt) 的三个独立目录均还原原始文件树。第一次手录候选 SHA 少一个字符，[检查拒绝继续](evidence/pin-check-01.txt)。复核 64 位十六进制值后才提取。级别 [5](evidence/cli-level5-01.txt) 和 [7](evidence/cli-level7-01.txt) 分别通过 Windows PowerShell 5.1 提取、程序启动、打包命令行和运行前后文件树检查。
- 对 Windows PowerShell 5.1 解出的级别 9 运行 [九项验收](evidence/accept/run.txt)。包括 Godot 无界面启动、启动器、桥接、命令行、指南、样例及 [Chrome](evidence/accept/chromium.txt)、[Firefox](evidence/accept/firefox.txt)、[WebKit](evidence/accept/webkit.txt)。三引擎分别跑桌面和窄屏。各组首启请求一次 WASM，往返期间无额外请求，均完成离线重载。Firefox 的旧 WASM 指令和 WebKit 的扩展警告保留。没有实测 Windows 11 24H2 资源管理器、人工桌面交互或物理手机。
- 旧的 [.7z 兼容问题](../package-105/evidence/compatibility.txt)仍然存在。这里的候选全是普通 ZIP。没有改变默认安装、依赖或许可。#112 审查仍待处理。

## 启动检查修复

[原验收程序](../package-105/accept.py)过去只看退出码。将 [#132 留存的 #123 故障导出和修复导出](https://github.com/114qq/VisualData/pull/132) 分别复制到隔离目录，使用相同启动参数。两次都退出 0。[故障版](evidence/boot-old-01.txt)的主脚本因缺少帮助脚本解析失败，[修复版](evidence/boot-fixed-01.txt)正常输出引擎版本。[新检查能区分两者](evidence/start-actual-01.txt)。该对照不涉及替换 #116 文件。

现在要求启动日志包含 Godot 版本且无 ERROR 或 FAIL 诊断，同时保留实际退出码检查。历史验收证据也验证启动日志。[五个模拟反例在旧检查下失败](evidence/start-red-01.txt)，[修复后通过](evidence/start-fixed-01.txt)。[旧包验收记录](evidence/old-evidence-01.txt)复核通过。启动日志不能证明界面可操作。

## 复跑

从仓库根目录运行。前五条不需要二进制。

~~~powershell
python -B qa/package-105/test_accept.py
python -B qa/package-105/test_budget.py
python -B qa/package-105/verify_results.py
python -B -W error qa/zip-deflate-105/test_repack.py
python -B qa/zip-deflate-105/check_results.py
python -B qa/zip-deflate-105/repack.py SPLIT/windows.zip OUT PATH_TO_7Z_EXE --level 9
python -B qa/package-105/budget.py windows OUT/deflate.zip --strict
Expand-Archive -LiteralPath OUT/deflate.zip -DestinationPath EMPTY_WINDOWS
python -B qa/package-105/accept.py SOURCE_116 EMPTY_WINDOWS WEB_TREE GUIDE_INPUTS RESULTS
~~~

按 [#121 输入说明](../size-116/REPRODUCE.md)准备分包。使用本机可信的 Windows 7-Zip 25.01 x64，选项来自随附帮助文件的 ZIP 压缩方法表。级别可选 5、7、9，每次使用未占用的输出目录。SOURCE_116 固定为 `33f3fb9a4d0101f2967e216c4135500b46ddba51` 干净工作树，WEB_TREE 与 GUIDE_INPUTS 沿用 [#127 验收输入](../package-105/README.md)。日志已规范化换行和本机路径，保留[原始捕获指纹](evidence/origin.json)。请 GPT 复核选档、元数据差异和启动反例。所有结果仅限软件验证。
