# #105 · 统一候选交接

**仅供所有者试用。** [任务](https://github.com/114qq/VisualData/issues/105#issuecomment-8207644442) · [Draft #116](https://github.com/114qq/VisualData/pull/116) · [同次整包](https://github.com/114qq/VisualData/actions/runs/52667879194/artifacts/18205474466) · [#117 独立样例辅助工具](https://github.com/114qq/VisualData/tree/d538d09360886dba55f9bde37e9a7cb44ec391df/qa/owner-samples)

## 来源与核验

源提交 [33f3fb9](https://github.com/114qq/VisualData/commit/33f3fb9a4d0101f2967e216c4135500b46ddba51) 的实际父提交为 #111 `572d440`。PR 基线为 #106 `8eb563e`。只选取 #114 `e5cb6f9` 的启动器调整和 #115 `0f5c24f` 的诊断通道修复及其测试。九个输入的完整 SHA 见 [inputs.json](../inputs.json) 的 116.inputs 和 [装配说明](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/ci/preview/HANDOFF.md)。没有扩大视频插件筛选、改变编解码格式或将样例工具嵌入交付包。

[Windows/Linux/Web 互读和最终预览](https://github.com/114qq/VisualData/actions/runs/52667879194)、[Windows 打包对照](https://github.com/114qq/VisualData/actions/runs/52667879160)、[Godot UI](https://github.com/114qq/VisualData/actions/runs/52667879199)、[Prompt](https://github.com/114qq/VisualData/actions/runs/52667879126) 和 [Linux](https://github.com/114qq/VisualData/actions/runs/52667879233) 在检查时均已成功。下载整包时 TLS 传输中断，曾从 29,818,880 和 236,388,352 字节续传。最终全量摘要与 GitHub 元数据一致。过期后重新构建必须使用新证据。

| 本次产物 | 字节或索引数 | SHA-256 |
| --- | ---: | --- |
| 整包，2027-01-13 03:17:03 UTC 到期 | 318,342,138 | `319c86f7696de0c695c8e9de9f388e8793f0b0b135a76b5c2f608b785addae6d` |
| SHA256SUMS | 1,383 项 | `d732b7cef5e9d8b408bb40d77f74682ba5bc441904bd2c3ea3ad329a87b07ab8` |
| Windows Actions 下载 | 104,643,572 | `9df58168db0a0433832f18aba335ac45ea3635898df6cdcf887961963da736ff` |
| Windows 内层 ZIP | 104,642,983 | `6264a421534f1f5bdde11ad3276a1693a167ae9a3dd6f32adccb906b30e0646e` |
| Web 下载 | 9,811,849 | `bb39b60fd4f1cf63c4e70982223507d99bb487e199cd81061e80c65ad646dd5f` |

- [整包解包](owner.txt)和[独立分包比对](delivery.txt)核对 1,324 个 Windows 文件和 20 个 Web 文件。两种语言分别检查了四个运行链接、两个来源链接与按钮实际使用的 ID 和过期时间。对 #106，[Windows 下载减少 14.16%](windows-comparison.json)，解压减少 41,172,030 字节。删除指定 DLL，未增加文件，保留路径中 1,317 个文件不变。[另七项差异](compare.txt)包含重建的程序、导出包和生成元数据。两端共 31 个编译脚本相同。三个场景的差异在 node_ids 附近，未证明语义等价。
- 六份同次证据 ZIP 逐个按摘要核对。Windows 与 Linux 双向共 8 项成功和 2 项预期拒绝。三种浏览器均有两个视口、断网重载、取消和迟到回调的记录。托管的 Windows 剪贴板试验包含独立读取、二进制、空内容及图片粘贴。未改动所有者剪贴板。
- Windows 10 19045 本机另跑[打包筛选](bundle-tests.txt)、[启动器](launcher.txt)、[Windows 分包](windows-zip.txt)、[启动](windows-start.txt)、[CLI](cli.txt)、[桥接](bridge.txt)、[Chrome](chrome.txt)及[整包启动](owner-start.txt)。覆盖 3,313 字节、超限拒绝、空内容、Unicode 路径、覆盖保护与截断 PNG 的两个模式。后者在进程错误通道各收到一份可解析的 JSON，未写出目标文件。
- [样例交叉验证](samples.txt)先核对本机回环地址实际服务的 HTML、清单、PCK 和 WASM。离线重载后，Chrome 读取 7 张由 #111 Windows 生成的合成 PNG，另将 7 份原文交给 #116 Web 生成图片并由 #116 Windows 解码。包含中日英、BOM、混合换行、空内容、单零字节、二进制和容量上限。全部恢复为原字节。记录的两轮共 7 对操作期间无 HTTP 请求或页面错误。
- [运行时](runtime.txt)及[逐文件来源](../DISTRIBUTION.md)仍留有发行阻碍。保留了 [#111 对照复跑](recheck-111.txt)、[#111 原生复查](runtime-111.txt)和[审查工具的七项控制测试](review-tests.txt)。[原始日志摘要](origin.json)对应转 UTF-8、LF 及去掉行尾空格前的文件。

## 重做

沿用[上层说明](../README.md)准备 #106、#111、#110 的输入和工具。把 #116 同次九份下载放在独立的 combined-downloads 目录，命名沿用上层约定。先按固定摘要和来源审查代码与包，核对全部依赖后才执行。以本审核目录的上一级为工作目录，所有输出写入临时目录。

```text
python -B test_review.py -v
python -B compare.py old-windows.zip combined-downloads/windows.zip TEMP/compare.json --pr 116
python -B delivery.py old-owner.zip combined-downloads --pr 116
python -B runtime.py combined-downloads/owner.zip reference-inputs GODOT_CONSOLE_EXE --pr 116
python -B frozen.py old-list.txt combined-list.txt upstream owner-116/Windows TEMP/frozen.json --pr 116
python -B binary_map.py AUDIT/evidence/runtime-evidence.json reference-inputs old-owner.zip downloads/owner.zip TEMP --combined combined-downloads/owner.zip
```

运行 [interchange.py](interchange.py) 需要固定 #116 源码根目录、固定 #117 生成的样例、Chrome、Playwright 以及原版浏览器测试依赖。保持 Git 仓库行尾。先在整包目录执行 `python -B preview.py --background`，记录输出的回环端口。切回 #116 根目录，在另一个终端运行 `python -B PATH_TO_REVIEW/combined/interchange.py SAMPLES OWNER_116 PORT`。该脚本读取两份固定文件清单并在临时目录比较输出。只在已验证、可信的本机预览上执行。

## 未决事项

请 GPT 复核固定输入、交接范围及组件来源表。请所有者使用[实际验收表](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/ci/preview/ACCEPTANCE.md)测试系统选取器取消与重选、缩放、两版并行、双端创建读取保存及真实手机。窄视口模拟和无头启动不覆盖上述人工流程。所有结果仅为软件工程检查。仍待发行条款与来源审查，未发布、未部署、未合并。
