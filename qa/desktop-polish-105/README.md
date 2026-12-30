# #105 · Windows 试用界面交接

[产品审查 #122](https://github.com/114qq/VisualData/pull/122) · [清单](manifest.json) · [完整测试结果](evidence/all-02/run.txt)

| 任务 | 修改前 | 修改后 |
|---|---|---|
| 创建 | [#116 原版](evidence/before/create-zh.png) | [首次提示](evidence/after/create-zh.png) · [640 × 480 英文](evidence/after/compact-en.png) |
| 读取 | [#116 原版](evidence/before/read-zh.png) | [新版](evidence/after/read-zh.png) |
| 帮助 | 原标题为 VisualData 0.1 | [点击 VDCode 0.1 Preview 或用键盘打开](evidence/after/help-zh.png) |

- 桌面仍使用原有生成、导入、读取和文件处理路径。标题键打开本地“关于与帮助”，可选使用指南、故障排查、隐私、反馈。显示当前 Windows 预览版及项目名。仅接受程序旁 SOURCE_COMMIT.txt 中的 40 位十六进制标识。开发环境与缺少有效记录的构建显示未知，不把当前源码或其他构建 SHA 硬编码进界面。
- 非阻塞提示可关闭。只在现有配置内增加 welcome_seen 布尔值，首次显示就记录，保留语言设置。写入失败时下次可能再次出现。没有保存用户输入、上传或启动外部链接。中文、英文、日文使用相同的目录与逻辑。
- 新测试覆盖缺失和异常来源标识、语言、首次与再次启动、键盘焦点、打开帮助时保留输入、640 × 480 的导航与帮助窗口边界。同步登记到原 Windows 冒烟工作流。未扩展它的触发范围。

## 实际验证

Windows 10 x64，Godot 4.6.3。以 [#116](https://github.com/114qq/VisualData/pull/116) 的 33f3fb9a4d0101f2967e216c4135500b46ddba51 为基线。第一次测试脚本有[类型推断错误](evidence/help-01.txt)。修正后发现[英文语言控件越界](evidence/help-02.txt)，640 像素宽窗口中右边界是 641。调整页签最小宽度后到 628。[最终截图日志](evidence/captures.txt)。另发现[帮助初始高度 486](evidence/help-bounds-before.txt)，在计算最小高度前给换行标签分配宽度，[复测高度为 330](evidence/help-bounds-after.txt)。两份几何日志末尾的强制缩放为诊断，比较的是首次打开尺寸。

[第一轮 16 项](evidence/all-01/run.txt) 完成后增加帮助尺寸回归，随后将 [Git 源码树](evidence/code-tree.txt) 导出到新目录，使用隔离应用配置、VDCODE_PYTHON 指向项目测试环境。[导入](evidence/clean-import.txt)、[启动](evidence/clean-start.txt) 和 [16 项重跑](evidence/all-02/run.txt) 均退出 0，无 ERROR 或 FAIL。包括 [帮助](evidence/all-02/test_preview_help.txt) 与 [完整用户流程](evidence/all-02/test_product_workflow.txt)。在仓库根目录先运行 Godot --headless --path godot/VDCodePrompt --editor --import --quit，再对该目录 tests/test_*.gd 逐一执行 --headless --path godot/VDCodePrompt --script res://tests/文件名。每项日志独立保留。

原图来自 [#122 的 PCK 记录](https://github.com/114qq/VisualData/blob/4fc03068fb66b5647cca7b5cc956e509f3762d32/docs/product/EVIDENCE.md)。修改后用同版本 Godot 运行分支源码的主场景，独立配置、--single-window 与帧后截图。未导出新的所有者试用版。系统选择器、真实 DPI、读屏、正式打包元数据展示和人工验收待测。日志转换为 UTF-8 LF 并清理控制符和本地路径，[原始摘要](evidence/log-origin.json) 可追溯。请 GPT 复核帮助内容、首次提示语义和窄布局。
