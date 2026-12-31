# #105 E · 修复桌面帮助脚本在导出时丢失

[认领](https://github.com/114qq/VisualData/issues/105#issuecomment-8246971333) · [故障报告](https://github.com/114qq/VisualData/issues/105#issuecomment-8247000535) · [#123 原版](https://github.com/114qq/VisualData/commit/6ce6b033a391ab967b6a20c9bbd66dc5980b6983) · [修复提交](https://github.com/114qq/VisualData/commit/5b325b7d3f19f355171e0fab5bc956501a4761c6) · [集成建议](INTEGRATION.md) · [测试清单](manifest.json)

## 可启动性

**#123 原始 Windows 导出无法正常加载主界面。** [导出](evidence/export-01.txt)返回 0。[直接运行 Windows 播放器](evidence/boot-before-01.txt)也返回 0，但日志报缺少 `res://scripts/desktop_help.gd`，主脚本解析失败。检查程序返回 1。仅在编辑器内运行界面测试会漏掉此错误。现有 Windows smoke 工作流也会扫描启动日志，不能用其他分支的工作流结果代替本次导出。

[Windows 和 Linux 两个预设](../../godot/VDCodePrompt/export_presets.cfg)都使用选定场景和额外资源清单。只加入遗漏的帮助脚本。[回归测试](../../godot/VDCodePrompt/tests/test_preview_help.gd)在两份[原预设都失败](evidence/preset-before-01.txt)，[修复后通过](evidence/preset-after-01.txt)。前后两次编译的 Windows exe 摘要相同，PCK 从 120,952 增至 124,432 字节，增加 3,480 字节。此处只统计桌面资源文件。Linux 只核对预设，未导出或执行。

- 从修复提交的干净副本重建，[导出日志](evidence/export-03.txt)出现 desktop_help.gdc 和 desktop_help.gd.remap，[直接启动日志](evidence/boot-after-02.txt)无脚本错误。[导入、启动和 16 个脚本](evidence/ui-01/run.txt)全部通过。源码测试以 VDCODE_PYTHON 指向本地 Python 环境。没有发布或重新打包完整安装程序。
- [原导出再现](evidence/probe-01.txt)和[修复后测试入口](evidence/probe-03.txt)均先运行原样复制的 exe 与 PCK，并查实际日志。随后测试入口只在新目录中把同一 exe 复制为 Probe.exe，使用独立 Probe.pck 通过 [Godot 资源包加载](https://docs.godotengine.org/en/4.6/tutorials/export/exporting_pcks.html)读取原应用 PCK，打开实际主场景和帮助对话框，检查可见 Label。未在应用包中加入测试代码。
- Windows 发布模板不带编辑器标记。三份测试副本的 exe 和产品 PCK 分别逐字节相同。[缺失](evidence/probe-03/absent.txt)、[有效](evidence/probe-03/valid.txt)、[格式错误](evidence/probe-03/invalid.txt)三种相邻文件对应 Build unavailable、完整源码提交、Build unavailable。辅助入口报资源 UID 警告，按文本路径加载成功，直接启动原应用时没有此警告。该测试不代表可见窗口、鼠标或读屏验收。
- [偏好测试](evidence/preferences-01.txt)故意写入不完整的配置段，确认解析错误被记录且文件逐字节保留。另以不存在的父目录触发两次预期保存警告。提示在首次显示时尝试记住，保存失败会再次出现。这覆盖解析和写入失败，未改动用户配置。
- [原归档只读核查](evidence/owner-01.txt)先验证 #116 整包 SHA-256，再确认 Windows 与 Web 的 SOURCE_COMMIT.txt 均对应 33f3fb9a4d0101f2967e216c4135500b46ddba51，且与指南两项一致。纯 Godot 导出目录没有相邻标记，完整打包的 [notices.py](../../ci/preview/notices.py)另行写入。#116 没有换成这次修复的提交号。

## 保留的失败和边界

首次直接调用图形子系统程序时[没有拿到退出码](evidence/about-untagged-01.txt)，[播放器原日志](evidence/godot-before-01.txt)可见解析错误。之后改用显式等待和独立日志。首次向发布版传递外部 [--script](https://docs.godotengine.org/en/4.6/tutorials/editor/command_line_tutorial.html)未得到[必要的断言输出](evidence/about-missing-01.txt)，因此未计为通过。初版独立测试入口的[预设缺字段](evidence/probe-02.txt)，加入 runnable、include_filter、exclude_filter 和 export_path 后复跑。路径过滤首次把 uid:// 识别成本机路径，后改为匹配盘符边界。原包也保留 .gd 引用字符串，不能按字符串存在性判断导出是否成功。以编译项、重映射和启动日志交叉检查。[原始日志摘要](evidence/origin.json)对应换行、终端颜色和本机路径处理之前。

重跑时使用受信任的本地源码与 Windows 模板，从仓库根目录执行下列命令。GODOT 是 4.6.3 控制台可执行文件，EXPORT 是刚导出的目录，NEW_DIR 必须不存在。最后的参数应当是该导出实际采用的提交。

```powershell
python -B qa/version-help-105/probe.py GODOT EXPORT NEW_DIR 5b325b7d3f19f355171e0fab5bc956501a4761c6
python -B qa/version-help-105/check_owner.py OWNER_ZIP
```

[偏好负例](preferences.gd)要求 QA_FRESH_PREFS 指向新的空目录，使用编辑器命令行运行。其余命令见清单。保留 #116 作为试用版本，等待跨分支独立复核。
