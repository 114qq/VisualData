# #105 · Windows 压缩实测与包体增长检查

**建议默认保留普通 ZIP，另把 7z 列为可选的小体积方案。** 内部验收输入仍为 [#116](https://github.com/114qq/VisualData/pull/116)。未发布安装器、下载链接或新试用包，未裁减任何依赖。#112 的 155 条分发审查路径仍受阻。

## 实际大小

只改变封装，Windows 目录仍为 1,324 个文件，程序和许可说明均保留。原始 ZIP、Web 加指南、Windows 包的口径请见 [#121](../size-116/README.md)。本次以其中的独立 Windows ZIP 为基准，避免把平台拆分的收益重复计入压缩。

| Windows 容器 | 实际字节 | 较基准减少 | 解压后文件总字节 | 7-Zip 解压一次 |
|---|---:|---:|---:|---:|
| ZIP DEFLATE 6 · 基准 | 101,773,678 | — | 279,176,512 | 2.193 秒 |
| ZIP DEFLATE 9 | 101,268,700 | 504,978（0.50%） | 279,176,512 | 2.180 秒 |
| 7z LZMA2 | 68,252,314 | 33,521,364（32.94%） | 279,176,512 | 3.186 秒 |

[各包摘要、选项和毫秒数据](evidence/measure.json) · [压缩与提取日志](evidence/packaging.txt) · [兼容性记录](evidence/compatibility.txt)

本机 7-Zip 25.01 提取三者，文件路径、SHA-256 以及 Windows 只读、隐藏、系统标志均一致。ZIP 9 还保留基线成员顺序、时间和属性。7z 不保存原始时间戳或跨平台权限记录，不适合还原项目档案。表中为文件长度之和，不含文件系统簇、临时空间或同时保留下载包的开销。测量条件为本地磁盘、单次执行和固定顺序，程序启动、系统缓存和查毒开销可能影响耗时。计时止于解压命令返回，后续校验单独执行。

**实际兼容性决定默认选项。** Windows 10 19045 自带 tar.exe 3.5.2 和 PowerShell 7.7 的 Expand-Archive 可完整提取 ZIP 9。tar.exe 提取这个 7z 时报告不支持 LZMA，退出 1，文件比对也失败。使用 7-Zip 提取成功。未把解压工具打入产品。[Microsoft 的格式说明](https://support.microsoft.com/en-us/windows/experience/storage-filemanagement/zip-and-unzip-files)列出 Windows 11 24H2 对 7z 的支持，尚未用该系统的资源管理器验证本候选。若未来提供两个入口，先显示 ZIP，在 7z 旁标明所需解压能力和两个包相同的解压后大小。

## 参考和取舍

- [7z 官方格式说明](https://www.7-zip.org/7z.html)列出 LZMA2 和固实压缩。本机使用 32 MiB 字典、64 MiB 固实分块。收益用于全新下载。局部更新的差量大小和低内存解压性能尚未测量。
- [Godot Windows 导出文档](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_windows.html)区分程序和项目数据。对应[固定清单](../size-116/evidence/files.csv)，VDCodePrompt.exe、cv2.pyd、OpenBLAS 分别为 104,659,456、90,035,200、20,415,488 字节，共占 Windows 文件总量 77.05%。若要继续降低解压占用，应另行评估同版本引擎和实际依赖的使用情况。压缩器无法减少已安装的字节，不能根据文件名删除库。
- 复核的 Web 加指南 ZIP 为 9,981,164 字节，文件总量 38,692,870 字节。沿用 [#121 本地网络结果](../size-116/README.md)，历史 Chrome 冷启动 gzip 正文 9,800,131 字节，Brotli 8,004,931 字节。网站、Web 应用、Windows、统一 QA 分开核算。这里没有部署或重复计量公网传输。
- 参考 [web.dev 性能预算](https://web.dev/articles/performance-budgets-101)，[budget.py](budget.py)同时比较 ZIP 实际长度、解压文件长度之和及路径增删，列出前十项原始和压缩字节增量。基准固定为 #121。适用于同一目录布局的 Windows 或 Web 加指南 ZIP。只读 ZIP 元数据，不解压、不执行，不能替代摘要或功能核验。7z 的固实分块不在这个逐文件 ZIP 比较器内。
- [GitHub Actions 上传组件](https://github.com/actions/upload-artifact)另有压缩级别。若后续经批准接入流水线，应在上传前核对内层下载包，另记外层归档实际大小。已压缩制品不应重复累计压缩收益。本次未改工作流或权限。

## 验收与复核

用 [accept.py](accept.py) 检查固定 #116 源码、原始指南所列的两个下载及解压内容，随后对 [ZIP 9](evidence/zip9/run.txt) 与 [7z](evidence/seven/run.txt) 各跑 9 条命令。使用同一份已核对的 #121 Web 加指南。两份 Windows 解压目录和临时配置各自独立。含无界面启动、启动器、桥接、命令行、双语指南、样例与三个浏览器。运行结束再比对解压目录。两次都通过。

| 引擎 | ZIP 9 | 7z |
|---|---|---|
| Chrome 159 | [桌面与窄屏](evidence/zip9/chromium.txt) | [桌面与窄屏](evidence/seven/chromium.txt) |
| Firefox 162 | [桌面与窄屏](evidence/zip9/firefox.txt) | [桌面与窄屏](evidence/seven/firefox.txt) |
| WebKit 27.2 | [桌面与窄屏](evidence/zip9/webkit.txt) | [桌面与窄屏](evidence/seven/webkit.txt) |

12 个本地浏览器报告均记录 Windows 编解码器与 Web 文件摘要、一次正常冷启动 WASM 请求、停服重载和样例读回。桌面覆盖空文件、二进制、混合换行与 BOM、3,313 字节边界和 3,314 字节拒绝、损坏 PNG、取消与迟到选择。窄屏覆盖文本和二进制子集。保留 Firefox 旧 WASM 指令及 WebKit 扩展警告。不代表实体手机、系统文件选择器、真实 DPI 或人工验收。

[六项工具测试](evidence/controls.txt)覆盖漏文件、平台混包、重复路径、ZIP 额外开销和解压增长等情况。另复制已核验的 Web ZIP，单独加入 13 字节的注释。命令行在两种模式均标识需审查，普通模式退出 0，严格模式按预期[退出 1](evidence/synthetic.txt)。[Windows 基准](evidence/budget-zip6.json)、[ZIP 9](evidence/budget-zip9.json)、[Web 基准](evidence/budget-web.json)均通过严格检查。此开关只作为明确选择的检查，不阻止有意新增文件的常规开发。

### 仅核对仓库证据

在本目录执行以下命令。脚本需同级的 [#121 目录](../size-116/README.md)，不下载二进制。

```powershell
python -B test_budget.py
python -B verify_results.py
python -B budget.py windows PATH_TO_WINDOWS_ZIP
python -B budget.py web PATH_TO_WEB_GUIDE_ZIP --strict
```

前两条无需提供制品。[证据交叉核验结果](evidence/verified.txt)对照 #121、两份运行摘要和 12 份浏览器记录。[原始日志指纹](evidence/raw.json)保留未规范化内容的字节数和 SHA-256。仓库文本统一换行并去除本机路径前缀。浏览器 JSON 只摘录上述核验需要的字段。所有检查均为本地执行，[执行清单](manifest.json)记录命令和限制。

### 重新打包与运行

沿用 [#121 输入准备](../size-116/REPRODUCE.md)。用本机可信的 7-Zip 25.01 x64 和对应测试环境，仅在本地全新目录操作。SPLIT 下的 windows.zip 与 web.zip 必须是 #121 从 #116 得到的精确分包，不能混用 Actions 里的独立下载。GUIDE_INPUTS 提供指南登记的两份原始下载。SOURCE_116 指向干净的 [33f3fb9](https://github.com/114qq/VisualData/commit/33f3fb9a4d0101f2967e216c4135500b46ddba51)。本次控制器使用 CPython 3.10.11 和 Playwright 1.66.1，测试浏览器与 Windows 编解码器依赖见 #121。每次使用新输出及单独的临时用户配置，命令中的大写路径代表本机绝对路径。

```powershell
python -B containers.py SPLIT/windows.zip SPLIT/web.zip OUT PATH_TO_7Z_EXE
python -B accept.py SOURCE_116 OUT/zip9 OUT/web GUIDE_INPUTS RESULTS_ZIP
python -B accept.py SOURCE_116 OUT/seven OUT/web GUIDE_INPUTS RESULTS_7Z
```

[containers.py](containers.py)只解压已固定摘要的输入，候选放在 OUT/windows-9.zip 和 OUT/windows.7z。输出目录必须尚不存在。只有执行 accept.py 才会运行经核对的产品程序。兼容性另用本机 `tar.exe -xf ARCHIVE -C EMPTY_DIR` 和 `Expand-Archive -LiteralPath ZIP -DestinationPath EMPTY_DIR` 各自提取，再将 containers.snapshot(EMPTY_DIR) 的 tree_sha256 与 measure.json 对照。每种情况使用不同的空目录。

## 交接

请 GPT 独立核对压缩容器的兼容性和下载入口建议，重点看 Windows 10 用户的默认选择与 Windows 11 24H2 资源管理器实测。在考虑任何依赖变更之前，请先核对三个最大组件的真实功能依赖与许可。未启用自动发布或默认体积限制。
