# VDCode 许可边界与交付检查 v0.1

[任务 #100](https://github.com/114qq/VisualData/issues/100) · 2026-12-29 · 工程调研，法律判断留给有资质的顾问

**建议保留开源核心，先补齐交付证据。** 为节省操作时间提供新工具、培训和集成支持具有可验证的价值。现有 Apache-2.0 代码可以被其他人按许可条件继续使用和再分发。包装、定价或网站文案不能取消他们已有的权利。任何专有扩展或双重许可提案均需另审。

## 可复核的来源

|检查对象|固定版本|实际观察|
|---|---|---|
|[main](https://github.com/114qq/VisualData/tree/71940589dad9eb58b82ce35c24534aff9ed3f761)|71940589dad9eb58b82ce35c24534aff9ed3f761|258 个跟踪路径，365 个可达提交。65 份 Python 源文件参与静态导入扫描|
|[Windows #93](https://github.com/114qq/VisualData/pull/93)|8ebf2f9bea1e0c403b5a28e7b07dddc55762c37d|345 个路径，366 个可达提交。检查了 [Windows 外层 ZIP](https://github.com/114qq/VisualData/actions/runs/52322463901/artifacts/18061682211)、校验清单及内层 1318 个归档条目|
|[Web #98](https://github.com/114qq/VisualData/pull/98)|446bb9a949608b662f8ea1a8798b6ebacb613f96|369 个路径，368 个可达提交。检查了 [Web ZIP](https://github.com/114qq/VisualData/actions/runs/52439425281/artifacts/18109098910) 的文件清单，含 Godot WASM 和 PCK|

三个源码快照的 [LICENSE](../LICENSE) 和 [CONTRIBUTING.md](../CONTRIBUTING.md) 分别同哈希。[README](../README.md) 与贡献说明声明 Apache-2.0。LICENSE 自初始提交 `196f5c3` 起存在，末尾的年份和所有者占位符属于许可证附录的示范文本。扫描未发现单独的项目 NOTICE、AUTHORS、CLA 或 DCO 文件。详情见[原始清单与哈希](evidence/audit.txt)和[声明、历史及文件版本](evidence/details.txt)。

全部可达提交的作者显示名均为 `114qq`，扫描未发现指定格式的共同作者或签署尾注。这只能识别 Git 记录。合并、导入、AI 辅助、雇佣关系、私人合同和第三方素材可能有其他来源。单一显示名无法证明完整著作权链、独家所有权或再次授权的权力。应为拟单独销售的每个文件建立来源表，逐项记录首个提交、作者或提供者、上游版本、许可证、修改、书面授权范围及未决事项。

## Apache-2.0 对工程交付的影响

以下归纳以 [Apache License 2.0 正文](https://www.apache.org/licenses/LICENSE-2.0.html)为准，[ASF FAQ](https://www.apache.org/foundation/license-faq.html)用于背景核对。项目没有宣称与 Apache 软件基金会存在隶属或认可关系。

- 第 2、4 节允许在相应条件下复制、修改、分发源码和目标形式，包括商业分发。现有许可是非排他的。下游也能合规修改、销售和维护副本。不能把基本读取、公开的 M001 实现或已分发的免费功能当成独家收费权利。
- 再分发时向接收人一并提供许可文本。改动过的文件需显著说明修改，在分发衍生源码时保留仍适用的归属、版权、专利及商标提示。上游随作品附有 NOTICE 时，按第 4 节保留相关可读内容。项目根目录没有 NOTICE 并不免除各依赖的要求。把许可证留在另一个 Git 仓库，不能直接证明二进制接收人获得了所需材料。
- 第 4、5 节涉及修改部分的附加条款与贡献提交。满足上游条件后可以研究自有增量的其他许可安排。贡献适用 Apache-2.0 与版权转让含义不同。先审核每个组件的权属、协议及实际耦合，不能根据进程或目录分隔直接认定法律独立。
- 第 3 节的专利授权有贡献范围和终止条件，不能据此保证没有第三方专利风险。第 6 节未普遍授予商标使用权。第 7–9 节涉及免责、责任及另行提供支持。服务承诺应明确签约方、范围、费用和责任，避免替其他贡献者承诺。

## 组件清单与核验缺口

[声明文件](../requirements-decoder.txt)没有锁定版本。以下版本仅描述核过哈希的候选包。开发机器的安装版本、研究依赖和实际交付物分别记录。

|对象|观测及许可线索|后续核对|
|---|---|---|
|main 解码与研究|基础依赖为 NumPy、opencv-python-headless、Pillow。[A11](../research/A0/requirements-A11.txt) 使用 opencv-python，[验证环境](../research/A0/requirements-validation.txt) 另有固定版本。两份研究脚本还引用 [qrcode](https://raw.githubusercontent.com/lincolnloop/python-qrcode/main/LICENSE)，上游含 BSD 条款及原项目说明|qrcode 出现在研究代码，未据此断定它随客户端分发。c32、channelbank、phaseclassifier、pilot 需结合相对模块或历史别名复查。按实际构建输出生成依赖清单|
|Godot 4.6.3|两个工作流都指定相同版本。[引擎采用 MIT](https://godotengine.org/license/)，另有[该版本第三方清单](https://github.com/godotengine/godot/blob/4.6.3-stable/COPYRIGHT.txt)|依据[引擎分发指引](https://docs.godotengine.org/en/stable/about/complying_with_licenses.html)，为离线包准备可读的引擎授权、版权说明及适用第三方声明。核对实际导出模板和资源，不能只查编辑器|
|Windows 封装|[工作流](https://github.com/114qq/VisualData/blob/8ebf2f9bea1e0c403b5a28e7b07dddc55762c37d/.github/workflows/visualdata-interop.yml) 选择 Python 3.11 和 PyInstaller 6 系列。[打包定义](https://github.com/114qq/VisualData/blob/8ebf2f9bea1e0c403b5a28e7b07dddc55762c37d/packaging/vdcode-codec.spec) 收集 cv2、numpy、PIL。[PyInstaller 许可例外](https://pyinstaller.org/en/stable/license.html)涉及生成包|核对实际版本、是否修改引导程序以及[Python 及所带组件的许可](https://docs.python.org/3/license.html)。例外不会替代依赖许可。实际 python311.dll 文件版本为 3.11.9|
|OpenCV 与 FFmpeg|opencv-python-headless 5.1.0.95 元数据指向 Apache-2.0。cv2 附 MIT 包装层声明和第三方文本，包含 LGPL 2.1 文本。实际存在 `opencv_videoio_ffmpeg510_64.dll`。[包来源](https://pypi.org/project/opencv-python-headless/)和 [FFmpeg 指引](https://ffmpeg.org/legal.html)|优先查明所带 DLL 的构建参数、来源、对应源码及再链接或替换要求，请顾问判断如何履行。勿仅因应用只处理 PNG 就假设视频库未分发。可另案评估去除非必要组件并完整复测|
|NumPy 2.4.6|[上游许可](https://numpy.org/doc/stable/license.html)和包内多份文件。分发元数据含 BSD-3-Clause、0BSD、MIT、Zlib、CC0-1.0。随附声明另列 OpenBLAS、LAPACK 和带 GCC 例外条款的运行库|保留各自声明和对应条款，核对实际 DLL。基础库的单一许可证字段不足以覆盖全部组件|
|Pillow 13.0.0 与 setuptools 65.5.0|Pillow 元数据为 MIT-CMU，许可文件含 FreeType、libpng、libwebp 等多个上游章节。setuptools 元数据和包内许可指向 MIT|保留包内许可及第三方章节。按实际扩展模块复核，许可文本列名不证明每项都已链接|
|其他 Windows 运行库|抽查到 [OpenSSL](https://openssl-library.org/source/license/) 3.0.13 文件标识，3.x 使用 Apache-2.0。另有 [libffi](https://github.com/libffi/libffi/blob/master/LICENSE)、UCRT、VCRUNTIME 和 MSVCP|补查各二进制来源、签名、版本及[微软重分发条件](https://learn.microsoft.com/en-us/cpp/windows/redistributing-visual-cpp-files)。文件版本仅用于识别|
|Web 测试与导出|[测试依赖](https://github.com/114qq/VisualData/blob/446bb9a949608b662f8ea1a8798b6ebacb613f96/web/requirements-test.txt) 为 [Playwright 1.66.1](https://raw.githubusercontent.com/microsoft/playwright-python/main/LICENSE) 和 [psutil 7.2.2](https://raw.githubusercontent.com/giampaolo/psutil/master/LICENSE)，上游分别声明 Apache-2.0 与 BSD-3-Clause|两者属于测试用依赖。Web ZIP 顶层无 Python 包。测试浏览器和开发环境不要一并上传。引用的上游分支可能移动，发布时以实际锁定版本的许可为准|

**交付缺口。** 两个 ZIP 的顶层未发现项目 LICENSE、独立的引擎许可或统一的第三方清单。Windows 的部分依赖已有嵌套声明。源码关键字命中的 Web `notice` 是界面消息区域。检查没有彻底审查 EXE、PCK、WASM 内嵌文本或链接内容，不能断言已经或尚未满足全部法律条件。

## 建议另开发布打包任务

1. 在独立候选分支从实际构建收集组件名、来源、版本、文件哈希、许可证、适用 NOTICE、修改记录和源码获取路径。保留原始声明，对未识别的二进制指定复核人。
2. 为 Windows 内层包及 Web 导出分别提供随包可读的许可材料，在用户能找到的位置给出入口。Web 检查断网后能否打开。CI 解包后校验清单及文件哈希，再跑既有单卡、离线及跨端测试。更新产物摘要和使用指南，保持旧验收 SHA 可追溯。
3. 对于未来工具，优先尝试新写、可单独卸载的本地任务调度程序，使用公开边界调用原有操作。独立记录源文件和素材来源，保留替换实现与移除工具后基础功能仍可用的测试。不变更本仓库许可。

**交给专业顾问的问题**

- 有无雇佣、共同创作、外包、历史导入、AI 工具条款或他人授权限制？哪些部分需要书面补充授权？
- 对拟售版本的实际耦合、复制与交付方式，哪些贡献可另行授权？双重许可需要哪些权利人同意？
- FFmpeg、GCC 运行库、引擎内置模块与 Windows 运行库的准确义务分别如何满足？声明、对应源码和可替换性应通过何种路径交付？
- 名称、图标、专利、支持责任、消费者退款、税务与销售地区有哪些需先解决的事项？

[商业模式](VDCode-BUSINESS-MODEL-v0.1.md) · [验证方案](VDCode-PRICING-VALIDATION-v0.1.md) · [审查方法与限制](HANDOFF.md)
