# #105 · 恢复图像依赖故障时的桌面错误提示

[认领](https://github.com/114qq/VisualData/issues/105#issuecomment-8248319389) · [#129 固定基线](https://github.com/114qq/VisualData/commit/5f139d898122140140c54dea54b521fb030ae70c) · [执行清单](manifest.json) · [日志复核](evidence/summary-01.txt)

在两份独立的 Windows 测试构建中以只读方式独占一个依赖文件，操作完成后释放句柄。没有删改运行库，也没有触碰 #116 试用包。测试脚本只应用于可丢弃的本地构建副本。

| 锁定条件 | 原版错误通道不符合约定 | 修复后 |
| --- | --- | --- |
| OpenCV | 生成、读取、检查 | 三者都报告组件不可用 |
| OpenBLAS | 生成、读取、检查，另有 91 字节安装提示进入 stdout | 三者都只在 stderr 输出一条 JSON |
| Pillow 的 _imaging | 生成 | 生成给出可操作提示，读取和检查仍成功 |
| 无锁 | 无 | 正常生成并校验，读取和检查恢复相同字节 |

[旧程序 7 项失败](evidence/locked-before-01.txt) · [新程序 28 项通过](evidence/locked-after-01.txt)。每种条件还验证 3,314 字节超限、已有目标优先、保存字节、另存 PNG。失败不发布目标或检查光栅，不保留临时目录。合法 3,313 字节成功时核对摘要。

## 机制和限制

[命令行桥接](../../vdcode_codec_bridge.py)只在导入图像模块时临时接收 Python 的两路输出，将加载时的 ImportError 和 OSError 转为固定失败码 codec_unavailable。容量及输出冲突判断仍在编码器导入前。异常处理不涵盖运行库进程崩溃、解释器本身无法启动或原生库直接写入文件描述符的情况。这里是每个任务各自启动的命令行进程，[Python 流重定向](https://docs.python.org/3.10/library/contextlib.html#contextlib.redirect_stdout)不适合移到并发线程共同使用的长驻服务。

[Godot](../../godot/VDCodePrompt/scripts/desktop_codec_job.gd)仅在非零退出且错误码及状态匹配时显示[本地翻译](../../godot/VDCodePrompt/i18n/interface.json)，不回显底层路径或安装命令。通过伪造私密诊断的[界面测试](evidence/godot/test_background_create.txt)确认。故障期间用同一份修复后的界面分别连接旧、新可执行文件，独占各自 OpenBLAS。[旧版 6 次提示失败](evidence/dialog-before-01.txt)，[新版中英日生成与读取 6 次通过](evidence/dialog-after-01.txt)，可重试，不能误存旧数据。原日志包含来自原生错误编码的 UTF-8 解析诊断。

## 执行证据

- [注入导入异常前测](evidence/source-before-01.txt)与[复测](evidence/source-after-01.txt)，[隔离早拒绝](evidence/early-01.txt)、[源码](evidence/bridge-01.txt)、[独立桥接](evidence/new-bridge-01.txt)、[打包用例](evidence/new-cli-01.txt)、[12 个往返和拒绝](evidence/decoder-01.txt)。
- [构建摘录](evidence/build-new.txt)保留 NumPy 测试子模块缺 pytest 的警告。[前后清单比较](evidence/size.json)显示本地编码器从 168,971,206 到 168,971,681 字节，增加 475 字节。两份标准库 zip 字节排列不同，逐项比较 151 个成员路径和内容相等。仅 exe 增长。沿用 #129 本地 CPython 3.10.11 环境，和 #116 交付工具链有别。
- [Godot 导入、启动和 15 项脚本](evidence/godot/run.txt)、[Windows 实际导出](evidence/export-01.txt)与[无界面启动](evidence/boot-01.txt)通过。该分支基于 #129，未叠加 #132 的帮助功能。
- [Web 导出及 24+8 个互读样例](evidence/web-build-01.txt)通过。[Chrome](evidence/browser-chromium-01.txt)、[Firefox](evidence/browser-firefox-01.txt)、[WebKit](evidence/browser-webkit-01.txt)桌面与窄屏共六组，均为新 Web 和本次 Windows exe。每组首启一次 WASM 请求，编解码期间无额外请求。保留已有的 Firefox 与 WebKit 警告。没有做网速或启动延迟比较。
- [本地原始日志摘要](evidence/origin.json)在替换机器路径和规范化换行前计算。仅构建工具日志保留版本、告警、完成和退出信息的摘录。无人工、物理设备或 Linux 故障注入验收。

## 复跑

在仓库根目录执行 `python -B qa/codec-imports-105/verify.py` 可复核已存证据。用 `pwsh -NoProfile -File qa/codec-imports-105/locked.ps1 -Folder TEST_BUILD -Python PYTHON` 可针对隔离的 Windows 编码器目录重测。

界面试验使用单独配置和临时目录，将 QA_CODEC 指向同一测试目录内的 exe，在独占 OpenBLAS 的只读句柄作用域内运行 [dialogs.gd](dialogs.gd)。请在正式工具链上复测并独立审查错误信息，保留 #116 原试用和 #112 分发限制。
