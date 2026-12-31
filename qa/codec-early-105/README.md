# #105 · 让 Windows 编码器先判断能否继续

2026-12-31 · [任务认领](https://github.com/114qq/VisualData/issues/105#issuecomment-8242359471) · [初始观测 #128](https://github.com/114qq/VisualData/pull/128) · [代码基线 #116](https://github.com/114qq/VisualData/commit/33f3fb9a4d0101f2967e216c4135500b46ddba51) · [执行清单](manifest.json)

**直接调用编码器时，三种错误的拒绝耗时中位数分别缩短约 118、125 和 131 毫秒。** 这里比较同一台 Windows 10 机器上两套本地构建，各场景只取六组热缓存数据。桌面端已有容量预检。正常生成耗时没有改善，试用包没有替换。

## 代码审查

[桥接程序](../../vdcode_codec_bridge.py) 原来在命令分派和编码入口提前加载图像库。现在先检查输出冲突，再打开源文件、检查 3,313 字节上限、限长读取并核对长度。满足条件后才加载图像模块。仍先设置 OpenCV 日志等级，解码入口保持原样。

写入临时文件时，制卡或读回抛出的 OpenCV 异常通过原有错误出口返回一条 JSON。保留逐字节读回和最终发布时的防覆盖操作。未变更 M001、依赖与[打包规则](../../packaging/vdcode-codec.spec)。

## 测量结果

| 独立进程的操作 | 旧版中位数 ms | 新版中位数 ms | 变化 |
| --- | ---: | ---: | ---: |
| 源文件 3,314 字节 | 244.45 | 126.35 | −48.31% |
| 已有同名输出 | 247.95 | 123.45 | −50.21% |
| 源文件缺失 | 253.40 | 122.00 | −51.85% |
| 合法 3,313 字节及读回验证 | 821.40 | 825.25 | +0.47% |

[配对程序](paired.py) 在计时前检查文件清单和标准库内容，每个条件做一次单独的进程映射采样与预热。六轮依次交替 AB、BA，每轮每版各执行四个操作。计时从创建进程前至取回输出，校验不计时。每次比对 JSON，成功时核对载荷和 PNG 摘要，失败时核对返回通道、输出和临时文件。详见[原始序列](evidence/paired.json)与[命令输出](evidence/pair-03.txt)。

- 旧版四项均采到 OpenCV 与 OpenBLAS 映射，新版只在合法输入中采到。采样可能漏掉短暂映射，也不能证明调用了哪些函数。
- 两个本地编码器目录均有 1,273 个文件，唯一差异是 `vdcode-codec.exe`。总长度从 168,971,135 增至 168,971,206 字节，增加 71 字节。没有打包体积收益。
- 本机用 CPython 3.10.11、PyInstaller 6.22.3、NumPy 2.2.6、Pillow 12.3.0 与 OpenCV headless 5.1.0.95。#116 使用 Python 3.11.9 等另一套环境。这里的两个构建只用于同环境对比，尚缺正式工具链复跑、冷启动和可见界面的人工验收。

## 可复查的失败与复测

1. [三项隔离回归](test_early.py) 用 [Python 隔离模式与禁用 site](https://docs.python.org/3.10/using/cmdline.html#cmdoption-I) 隐藏项目模块和第三方依赖。[旧版三项失败](evidence/before-01.txt)，[新版三项通过](evidence/after-01.txt)。该条件故意放大提前导入问题，正常安装的旧版仍能返回预期 JSON。
2. [第一次运行](evidence/pair-01.txt) 中清空的工具路径导致采样程序缺少 psutil。只在测量环境恢复了已有工具。[第二次](evidence/pair-02.txt) 在计时前被标准库内容检查拦下。首次构建的 151 项中，[`_collections_abc.pyc` 有 20 个字节不同](evidence/zip-diff-01.txt)。
3. 参考 [PyInstaller 可复现构建说明](https://pyinstaller.org/en/stable/advanced-topics.html#creating-a-reproducible-build)，仅给两次重建进程设置相同的 `PYTHONHASHSEED=20261231`，保留比较条件。[重建的标准库档案及成员一致](evidence/zip-diff-02.txt)。一次复测不足以确认首次差异的唯一原因。四次构建均报 numpy.f2py.tests 缺 pytest 的收集警告，现有 spec 排除 pytest。见[旧版](evidence/base-build-02.txt)与[新版](evidence/new-build-02.txt)。
4. [源码桥接测试](evidence/source-01.txt) 含两种模拟原生异常，[解码器测试](evidence/decoder-01.txt) 含 12 次往返和一次拒绝。[独立程序桥接](evidence/new-bridge-02.txt)及[打包测试](evidence/new-cli-02.txt)通过，覆盖 Unicode 路径、容量、损坏 PNG 和拒绝覆盖。
5. 在[待测代码树](evidence/code-tree.txt)导出的干净副本中运行 Godot 4.6.3 无窗口模式，使用源码桥接。[导入、启动与 15 个脚本](evidence/godot/run.txt)均退出 0，未检出脚本错误。#116 原 Web 与本次候选 exe 完成 [Chrome](evidence/browser-chromium-01.txt)、[Firefox](evidence/browser-firefox-01.txt)、[WebKit](evidence/browser-webkit-01.txt) 各两组测试。桌面覆盖边界值，窄屏模拟只跑较小子集。保留 Firefox WebAssembly 弃用警告和 WebKit WebGL 扩展警告。未用真机或开展物理实验。

## 让依赖不可读的对照

[隔离脚本](locked.ps1) 只对两套本地构建副本执行，使用 [FileShare.None](https://learn.microsoft.com/en-us/dotnet/api/system.io.fileshare) 以只读方式分别独占 cv2.pyd 和 OpenBLAS DLL。每次测试启动新进程并在 finally 释放句柄，不删除或改写文件。只在一次性构建目录使用。

[初次失败](evidence/locked-01.txt)发现 OpenBLAS 无法导入时，OpenCV 还在 stdout 印出缺少 NumPy 的安装提示。对有意破坏的导入增加精确提示检查，同时要求 stderr 含 DLL 加载失败。[复测](evidence/locked-02.txt) 记录 12 个子进程结果。旧版在两种锁下都无法给出超限答复，新版在两种锁下均对 3,314 字节只返回一条 stderr 容量错误，stdout 为空。合法 3,313 字节在这两种锁下两版都触发预期导入失败，释放后均恢复成功。**依赖损坏时合法输入的导入诊断仍不符合 JSON 通道约定**，单列后续问题。锁定测试证明拒绝路径可以不依赖这些文件，无法覆盖其他系统的所有加载行为。

## 交接给独立审查者

从仓库根目录运行下列命令。前者复核已保存的摘要和退出记录，后者重新启动三个隔离子进程。

```powershell
python -B qa/codec-early-105/verify.py
python -B qa/codec-early-105/test_early.py
```

[复核输出](evidence/verified.txt) · [原始日志长度及 SHA-256](evidence/origin.json) · [已提交文件清单](manifest.json)。日志移除本机路径、终端颜色及多余空白。构建日志只保留版本、告警、错误、完成及退出信息。浏览器 JSON 仅保留与互读、缓存和版本有关的字段。源码树标识取自加入本目录前的 Git 索引。

请用 #116 的依赖版本从两个干净目录分别重建，排除测试工具路径污染，以 `python -B qa/codec-early-105/paired.py BASE_DIR NEW_DIR FRESH_DIR` 比较两份包含 exe 的目录。第三个参数需为尚不存在的结果目录。优先复核输出冲突优先级、制卡与读回失败清理、合法边界的字节一致性。保持 #116 试用和 #112 分发限制，等待独立审查。
