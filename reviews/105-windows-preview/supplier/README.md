# #112 · 供应方取证与专业复核

对应 [#100](https://github.com/114qq/VisualData/issues/100) 与 [#105](https://github.com/114qq/VisualData/issues/105)。基于 [338d059 的原始审查](https://github.com/114qq/VisualData/tree/338d0590ee00adf8d33f5962a4e0e6e79d78e6f4/reviews/105-windows-preview)。**全部 155 条仍为 BLOCKED**。未联系外部机构，未取得供应方证明，没有放行决定。

[逐组问题](groups.csv) 将官方来源线索、构建方缺口、专业审查问题分列。[原始文件表](../binary-map.csv) 和 [登记表](../component-register.csv) 以 group 联查。JSON 请求按构建展开为 463 项，包含 PR、提交、运行编号、原包编号及摘要、包内路径、文件摘要、可定位的上游成员和随包声明线索。原始范围见 [分发审查](../DISTRIBUTION.md)。不能由这份映射推定内嵌成分已穷尽。

## 优先顺序

| 请求 | 负责方应补的关键证据 | 复核边界 |
|---|---|---|
| P01 | 构建负责人交付原始 bootloader、PE 修改、签名与 PYZ 对应表 | [PyInstaller 说明](https://pyinstaller.org/en/stable/license.html) 供审查。分开核对加载器、引导脚本、运行时 hooks 和内嵌工具模块 |
| P02、P03 | [OpenCV wheel](https://pypi.org/project/opencv-python-headless/5.1.0.95/) 对应的源码、CMake、链接信息，以及单独的 FFmpeg 配置 | [FFmpeg 核查线索](https://ffmpeg.org/legal.html)。P03 只有 #106。后两版仍通过 P02 核对其他静态或动态引入 |
| P04、P05 | [NumPy](https://pypi.org/project/numpy/2.4.6/) 的编译和库文件清单，另取数值库修订与编译运行库来源 | [OpenBLAS 资料](https://www.openmathlib.org/OpenBLAS/docs/distributing/) 和 [GCC 运行库例外文本](https://github.com/gcc-mirror/gcc/blob/master/COPYING.RUNTIME) 分项核查，另查 LAPACK |
| P06 | [Pillow](https://pypi.org/project/pillow/13.0.0/) 的 8 个扩展各自编入哪些编解码器 | 按实际链接结果核查所有附带条款，包括界面未调用的库 |
| P07、P08、P09、P12 | [CPython 3.11.9](https://www.python.org/downloads/release/python-3119/) 构建记录、OpenSSL、libffi 和冻结标准库分别对应的源码与修改 | 按二进制核查。155 个标准库归档成员与本项目的 155 条映射属于两种统计 |
| P10、P11 | Windows 构建方提交 SDK、工具链、具体分发清单和来源路径 | 分开处理 [UCRT](https://learn.microsoft.com/en-us/cpp/windows/universal-crt-deployment)、[VC 运行库](https://learn.microsoft.com/en-us/cpp/windows/determining-which-dlls-to-redistribute) 和 NumPy 改名副本 |
| P13、P14、P15 | 引擎模板、项目导出与指南素材分别追溯 | 引擎链接成分、导出资源和各资产创作权限分别确认。历史版本以每项的 commit 为准 |

## 供项目负责人转交的请求正文

请按附件中每项的提交、归档及文件 SHA-256 确认实际交付字节。对共用的材料可交一次，但请列出适用的全部文件与构建。请分别提供以下资料，无法提供时标明原因、责任方与可取得时间。请勿发送密钥、账号、未脱敏日志或未经许可的非公开材料。

1. 上游版本、源码 URL 与归档 SHA-256、标签、完整提交、所有补丁和差异。附构建日期、环境、工具链、命令、开关、编译与链接报告及签名阶段。
2. 逐项指明仅用于构建、随包交付、静态链接、动态加载或生成嵌入。对生成文件附输入到输出的映射。只在构建时使用的判断需有构建图或归档清单支持。
3. 适用的 LICENSE、NOTICE 及第三方文本原始字节摘要，包内可见路径或合并文本位置。列明相应源码、对象文件、重新链接、替换或分发所需材料及提供方式。
4. 回答附件中该组的 supplier_gap。每项注明答复人角色、日期、证据标识、文件与适用版本、未知项和不适用依据。reviewer_question 交由独立专业人员判断。

## 专业复核清单

- [ ] 根据 [输入](../inputs.json) 和 [声明摘要](../notice-hashes.json) 核对答复的版本、路径、字节和实际目标分发方式，记录证据来源和可审阅位置。
- [ ] 将仅构建工具与实际交付物分开。P01 逐项说明冻结模块与 hook，P02 与 P03 分开，P04 与 P05 分开，P07 到 P12 各自复核。
- [ ] 对照各组件所用版本的原始文本，说明作者、修改记录、声明位置、适用例外、对应源码、替换或重链接材料和未解决条件。
- [ ] 按构建、路径、分发方式记录审查人、日期、依据、待办和意见。未知、冲突或缺证继续 BLOCKED。摘要相同或签名有效仅能支持来源核对。
- [ ] 由所有者另行决定是否发起变更、人工验收和发布审议。本任务没有发布授权，也未改动任何候选或许可文件。

## 这轮取得的证据

[参考输入](upstream.json) 单独记录 5 个归档的再次核验、[5 对工具 wheel 与源码包](../inputs.json)、PyInstaller 原始 run.exe、4 份 hook 源文件与 COPYING 的 SHA-256。用 [#116 的 spec](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/packaging/vdcode-codec.spec) 和 [冻结模块记录](../frozen.json) 继续追溯。上游 hook 文件的散列不能证明实际冻结字节的版本。候选中 767 个 PYZ 名称里的 64 个工具相关名称仍需逐项确认。

[CPython 标签脚本](https://github.com/python/cpython/blob/v3.11.9/PCbuild/get_externals.bat) 的实测摘要和两次获取一致。脚本列出 libffi-3.4.4 与 openssl-bin-3.0.13。这里只确认脚本内容，尚未证明特定 DLL 的源码修订与构建开关。

[三份源码索引](source-leads.json) 仅为 PyPI 元数据。Pillow、NumPy、OpenCV 源码传输中断，未成功取得完整包。保留[首次失败](logs/source-fetch.txt)、[断点重试](logs/source-resume.txt)、[第二次重试](logs/source-retry.txt)和[最后一次记录](logs/source-final.txt)。没有使用残缺归档。即便日后取得源码，仍需供应方证明与目标构建的对应关系。

## 本地复核

在本目录以 Python 3.10.11 运行。仅生成本地请求，不发送。输出目录必须是新目录。

~~~powershell
python -B packets.py
python -B packets.py --out .\local-requests
python -B test_packets.py
python -B ..\test_review.py -v
~~~

[请求摘要](logs/requests.txt) 可在无网络环境复算。每份均含 request_for_each_item、独立缺口和专业问题。reference_archive_sha256 为空表示没有与该项直接对应的上游归档。原始 Godot 模板摘要沿用 [#110 固定参考](https://github.com/114qq/VisualData/blob/edfa4b3986d5ba5b03fcb50e9ff5006309910b75/ci/preview-audit/references.json)。有原始输入时，使用该 references.json、其中 packages 各文件所在目录、[五对工具包](../inputs.json) 目录及原始 get_externals.bat 分别作为 [references.py](references.py) 的四个参数，输出与 upstream.json 比较。所有步骤只读引用文件，无需导入第三方代码。

[三份原始 ZIP 重新生成的表](logs/remap.txt) 与前一版完全一致。另逐项将请求的文件、构建和声明位置与对应 ZIP 内的索引[交叉核对](logs/links.txt)。[现有 7 项测试](logs/test-old.txt) 与 [6 项请求控制](logs/packet-tests.txt) 已执行。完整记录见 [证据清单](../manifest.json)。请 GPT 复核分组和优先级，再由项目负责人按实际供货关系决定转交范围。
