# #105 Task B / #100 · 分发前证据与待办

适用 [#106](https://github.com/114qq/VisualData/pull/106)、[#111](https://github.com/114qq/VisualData/pull/111) 和 [#116](https://github.com/114qq/VisualData/pull/116) 的固定预览。状态为**待专业审查**。这里记录技术来源与建议负责人。暂不公开分发、部署或承诺商业授权。

[本轮供应方取证与专业复核](supplier/README.md) 可按 15 组生成逐项待补清单，覆盖三版共 463 个实际存在的文件与构建组合。所有条目仍待审查。

## 按文件核对

1. 从 [binary-map.csv](binary-map.csv) 按相对路径查各版本 SHA-256。三份包的并集共 155 条，#111 和 #116 各有 154 条。唯一的 ABSENT 是独立视频插件。覆盖三份包中全部 EXE、DLL、PYD、WASM、LIB 及 [binary_map.py](binary_map.py) 定义的 JS、PCK、ZIP、图像与指定二进制数据类型。并集 155 条不能代替整包索引或内嵌依赖清单。
2. reference 和 member 对应归档及成员。上游文件的摘要和版本来自 [#110 固定证据](https://github.com/114qq/VisualData/blob/edfa4b3986d5ba5b03fcb50e9ff5006309910b75/ci/preview-audit/evidence/runtime-evidence.json)。[复算日志](combined/map.txt)包括额外 21 个 NumPy .lib 的同路径、同字节 wheel 匹配。UCRT 仅能追溯到签名版本。没有独立成员的生成物需回查 [inputs.json](inputs.json) 中的源提交与构建。
3. 按 group 联查 [component-register.csv](component-register.csv) 的 15 组。记录已知平台、版本、构建参数、适用条款线索、尚缺的对应源码或链接信息及拟请谁提供。notice_leads 的路径由 [notice-hashes.json](notice-hashes.json) 给出九份文件的实测摘要。三份发行样本中每条线索的文件字节均相同。路径只供查找，尤其不能用 Python 许可文本替代 Microsoft 的分发依据。
4. 155 条状态均为 BLOCKED，含 #106 独有行。待核对内容包括生成启动器的构建与修改、实际静态链接组件、声明位置、可能的源码提供或重新链接要求。请供应方补证据后交专业审查。签名、同名源码、相同字节和通过功能测试均不能单独授予分发权限。

[#116 原生文件复查](combined/runtime.txt)确认 100 项，其中引擎模板 2 项、上游归档匹配 53 项、签名 44 项，另有 1 个生成启动器待查。对 #106 的 99 个保留原生文件逐字节相同，只有生成的程序变化。与 #111 比，映射表中另有标准库 ZIP、两个 PCK、缓存脚本的原始摘要变化。[冻结清单复查](combined/frozen.txt)得到的名称与七份声明比对结果仍同 [frozen.json](frozen.json)。引导器例外、运行时 hook、导入的工具模块以及纯构建时工具必须分开复核。以下原始分析保留当时两份预览和隔离实验的边界。

## 最需要复核的发现

对两份实际下载的启动器分别执行 [PyInstaller 归档查看器](https://pyinstaller.org/en/stable/advanced-topics.html)。两份列表相同，均有 767 个 PYZ 模块名。除常规引导代码、项目入口、NumPy、PIL 与 Python 库外，以下 **64 个名称**可以在相应 wheel 中找到源码路径。[逐名证据](frozen.json)和[上游 wheel、源码归档的 URL、长度和 SHA-256](inputs.json)可供复核。源码版本来自实际 BUILD-ENVIRONMENT.txt。按 PyPI 返回的摘要核对了五份 wheel 与五份源码包。按名称匹配无法确定编译内容或实际执行路径。

| 工程来源 | 名称数 | wheel 提供的文本和需核对的范围 |
| --- | ---: | --- |
| [PyInstaller 6.22.3](https://pypi.org/project/pyinstaller/6.22.3/) | 23 | COPYING.txt，区分 bootloader、runtime hooks 和 PyInstaller.utils、building、lib.modulegraph 等工具代码。核对例外覆盖范围和内含第三方来源 |
| [altgraph 0.17.5](https://pypi.org/project/altgraph/0.17.5/) | 4 | LICENSE，元数据标记 MIT，核对版权与随附文本 |
| [packaging 26.4](https://pypi.org/project/packaging/26.4/) | 14 | LICENSE、LICENSE.APACHE、LICENSE.BSD，核对 Apache-2.0 OR BSD-2-Clause 的选择与保留方式 |
| [pefile 2024.8.26](https://pypi.org/project/pefile/2024.8.26/) | 5 | LICENSE，元数据标记 MIT，需覆盖 ordlookup 及内含表 |
| [pywin32-ctypes 0.2.3](https://pypi.org/project/pywin32-ctypes/0.2.3/) | 18 | LICENSE.txt，元数据标记 BSD-3-Clause，核对 win32ctypes 的归属与条款 |

这七份参考文本的 SHA-256 均未命中任一候选 Windows 独立文件。原包与候选的声明内容一致。换行、合并文本或嵌入可能改变结果，不能据此直接判定缺失或违规。**发行工程**需给每项建立“所含模块 → 发行文件及位置 → 对应上游版本/修改 → 保留文本或移除理由”的记录，交专业人员判断。请特别审查 [PyInstaller 许可中的范围](https://pyinstaller.org/en/stable/license.html)，不能将整个归档视作只有引导程序。

## 责任与所需材料

原生证据来自 [#110 的逐文件映射](https://github.com/114qq/VisualData/blob/edfa4b3986d5ba5b03fcb50e9ff5006309910b75/ci/preview-audit/evidence/runtime-evidence.json)、[固定上游包](https://github.com/114qq/VisualData/blob/edfa4b3986d5ba5b03fcb50e9ff5006309910b75/ci/preview-audit/references.json)、[候选复核](logs/recheck-native.txt)及[实际 Windows 差异](windows-comparison.json)。签名验证身份，哈希建立内容联系。两者都不能单独决定再分发权。以下每一行都未关闭。

| 组件与证据 | 责任来源与需收集的材料 | 交由专业审查的问题 |
| --- | --- | --- |
| 项目、启动器和冻结模块 | 项目维护者核对提交、贡献者、外来资源、生成文件、源码变更说明及 [Apache-2.0](https://www.apache.org/licenses/LICENSE-2.0.html) 下的 LICENSE 与适用 NOTICE。构建负责人保留 [spec](https://github.com/114qq/VisualData/blob/572d440d0386bc757165c4d3333b7e8793007f3f/packaging/vdcode-codec.spec)、Python 与安装清单、PE 生成步骤、PyInstaller 源码及 run.exe 参照哈希。另核对引导脚本、运行时 hooks 和 155 项标准库 | vdcode-codec.exe 是生成物，未与原始引导器逐字节匹配。需说明每个嵌入组件的来源，区分分发和仅构建使用，确认修改、版权、源码提供与工具例外条件 |
| OpenCV / FFmpeg | 包维护者向 [opencv-python](https://github.com/opencv/opencv-python) 追溯 5.1.0.95 headless wheel 的 OpenCV 源码、构建命令、链接表及 LICENSE.txt、LICENSE-3RD-PARTY.txt。原包另需对应的 FFmpeg 源码、补丁、编译开关与二进制对应关系 | #111 移除且只移除已知 DLL，cv2.pyd 和通用声明仍在。确认静态或其他库引入情况。按 [FFmpeg 上游说明](https://ffmpeg.org/legal.html)核对实际配置涉及的来源提供、替换/重链接、许可声明和地域限制。不得仅凭移除文件删声明 |
| NumPy / OpenBLAS / LAPACK / GCC | 数值依赖维护者保存 [NumPy](https://numpy.org/doc/stable/license.html) 2.4.6 wheel 的 dist-info/licenses/LICENSE.txt、各第三方文本、libscipy_openblas64_*.dll 与 msvcp140-*.dll。索取 [OpenBLAS](https://www.openmathlib.org/OpenBLAS/docs/distributing/) 和 LAPACK 具体版本、工具链、链接方式、补丁、对应源码与运行库版本 | 内附文本列出 BSD-3-Clause、BSD-3-Clause-Open-MPI、GPL-3.0-or-later WITH GCC-exception-3.1。审查 [GCC 运行时例外](https://github.com/gcc-mirror/gcc/blob/master/COPYING.RUNTIME)的适用前提、其他嵌入组件及 Microsoft 条款 |
| Pillow / 图像库 | 图像依赖维护者保存 [Pillow](https://pillow.readthedocs.io/en/stable/about.html) 13.0.0 的 dist-info/licenses/LICENSE、源码、轮包构建选项、所含 .pyd、静态依赖清单及实际链接版本 | 内附文本涉及 brotli、FreeType、HarfBuzz、LCMS、libavif、libjpeg-turbo、libpng、libwebp、OpenJPEG、TIFF、xz、zlib-ng。逐项核实实际纳入范围、归属和许可选择。产品只使用 PNG 不能排除其他分发义务 |
| CPython / OpenSSL / libffi | Python 打包人保存 [CPython 3.11.9 构建输入](https://github.com/python/cpython/blob/v3.11.9/PCbuild/get_externals.bat)、官方嵌入包、[Python 许可](https://docs.python.org/3.11/license.html)与 PYTHON-LICENSE.txt。_ssl.pyd、libssl-3.dll、libcrypto-3.dll、libffi-8.dll 都可匹配嵌入包。两个 OpenSSL DLL 的文件版本为 3.0.13。索取[对应许可及源码](https://github.com/openssl/openssl/blob/openssl-3.0.13/LICENSE.txt)、NOTICE、libffi 版本和修改记录 | PYTHON-LICENSE.txt 内见 libffi 与 Microsoft 条目，未找到明确的 OpenSSL 版本文本。核对单独或合并文本、本地修改、适用的出口和维护要求。版本信息仅作线索 |
| UCRT 与 VC 运行库 | Windows 构建负责人取得构建机 SDK/工具链来源、适用授权、REDIST 可分发清单与安装模式。43 个 api-ms-win-* 加 ucrtbase.dll 共 44 个签名项。ucrtbase 版本 10.0.26100.1742。另有 Python 来源的 VCRUNTIME140 和 VCRUNTIME140_1，版本均为 14.38.33126.1，以及 NumPy 中重命名的 msvcp140 | 按 [UCRT 部署方式](https://learn.microsoft.com/en-us/cpp/windows/universal-crt-deployment)和 [DLL 分发清单核对方法](https://learn.microsoft.com/en-us/cpp/windows/determining-which-dlls-to-redistribute)确认来源和随应用分发资格。评估系统提供或官方安装程序方案及最低系统版本。禁止仅凭 Microsoft 签名放行 |
| Godot、模板及 Web | 引擎负责人保留 Godot 4.6.3 模板与 [上游要求](https://godotengine.org/license/)、引擎修订、导出参数、Web JS/WASM 依赖、资源字体和随包声明。对照两端运行时的 99 条归属和 19 份文本 | 复核模板中的静态组件和项目资源是否都在可访问的归属位置覆盖。未对 Web 与 Windows 的权利做一揽子推断 |

## 隔离实验与下一步

[打包脚本](https://github.com/114qq/VisualData/blob/572d440d0386bc757165c4d3333b7e8793007f3f/packaging/vdcode-codec.spec)调用 [collect_all](https://pyinstaller.org/en/stable/hooks.html)。本机 [xref 依赖图](https://pyinstaller.org/en/stable/when-things-go-wrong.html)显示 numpy._pyinstaller.hook-numpy 导入 PyInstaller.compat 和 PyInstaller.utils.hooks。两份托管程序中也发现这个模块名。以下为本机 Python **3.10.11** 的验证，不能外推到托管 3.11.9。

在 #111 工作树外创建[临时 spec 差异](logs/probe-change.txt)，从自动收集的隐式导入与数据中去掉 numpy._pyinstaller 目录，仍执行标准打包 hook。每组单独使用空构建目录。PyInstaller 对 numpy.f2py.tests 均给出 pytest 不可用警告，本次没有执行上游 NumPy 测试。

| 本机对照 | 文件数 | 解压字节 | PYZ 名称数 | 观察 |
| --- | ---: | ---: | ---: | --- |
| #111 本机构建 | 1,280 | 169,864,654 | 969 | 包含上述五组工具，版本与托管环境有别 |
| [首次临时构建](logs/probe-delta.txt) | 1,265 | 168,729,961 | 690 | 搜索路径带入浏览器环境的 psutil 7.2.2，新增 _psutil_windows.pyd。剔除此组作为对照，保留[CLI](logs/probe-codec.txt)与[桥接](logs/probe-bridge.txt)原记录 |
| [匹配搜索路径重建](logs/probe-clean-delta.txt) | 1,264 | 168,586,910 | 685 | 未新增路径或 PYZ 名称。去掉 284 个名称，含 PyInstaller、setuptools 等。还减少 _uuid.pyd、导入元数据及一个声明路径。[CLI](logs/probe-clean-codec.txt)和[桥接](logs/probe-clean-bridge.txt)通过 |

建议 GPT 评估单独的后续构建对照。先隔离构建与浏览器依赖，固定 3.11.9 轮包和来源，比较导入图、动态加载、完整声明和所有负向控制。只有在 Windows UI、跨端、剪贴板和 Web 全量复核后再讨论是否采用。此处没有扩大 #111 排除规则，没有将实验生成物交付使用。
