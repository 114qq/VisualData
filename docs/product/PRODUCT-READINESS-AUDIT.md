# VDCode 0.1 Preview · 产品就绪审查

[任务](https://github.com/114qq/VisualData/issues/105#issuecomment-8221650934) · [本地标注页](REVIEW.html) · [设计系统](DESIGN-SYSTEM.md) · [Windows 分发与功能边界](DISTRIBUTION-OPTIONS.md) · [实测记录](EVIDENCE.md)

**结论**　建议继续用 #116 做受控试用。对外分发前首先解决离线状态误报、输入前的明文提示和 [#112](https://github.com/114qq/VisualData/pull/112) 的来源缺口。版本和操作入口排在下一批。现有生成、读取、三语和高级检查均可复用。

## 一次可复现的离线误报

2026-12-30，使用原始 #116 Web 导出、Windows Chrome 159 和新的临时浏览器配置。首次成功加载后，测试配置中有 14 个应用缓存条目。仅清除此来源的应用缓存，保留已注册的 service worker。联网刷新成功，页面显示“可离线使用”，此时缓存中找不到 index.html 和 index.wasm。将这个测试上下文设为离线后刷新，Chrome 返回 ERR_FAILED。[原始探针结果](evidence/probe-01.txt) · [误报界面](screens/web-missing-cache.png)。

[启动逻辑](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/static/app.js#L356-L392) 在已有控制器时直接将状态标为离线可用。[worker](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/worker.js) 在安装时预缓存，在命中失败时回源，未重建缺失的条目。[控制器](https://developer.mozilla.org/en-US/docs/Web/API/ServiceWorkerContainer/controller) 只能说明页面受控。常规首次安装后离线读回通过和这次失败可以同时成立。本次人为移除测试缓存，实际存储压力下的自动驱逐频率未知。

建议在启动阶段由当前 worker 只读核对其作用域、版本和必需资源列表。完整时显示“可离线使用”，缺项、异常、无确认时显示“需联网”。避免二次下载 WASM 或自动刷新活动页面。后续再评估显式修复缓存。测试应覆盖部分与全部缺失、旧版与新版交接、控制器不可用、无缓存权限、离线首次打开和读写中升级。

## 产品地图与两条使用路径

| 入口 | 目前证据 | 下一步 |
|---|---|---|
| [介绍站 #102](https://github.com/114qq/VisualData/blob/c8a3604ddac28fe4b32bb7d7508370fab58277f1/launch/README.md) | 中英双语 14 页，首页、上手、教程、常见问题、隐私、下载和反馈。静态站点与 Godot 导出分离 | 把“了解用法”和“开始使用”分开，提供准确的 Windows 与 Web 去向。保留轻量首页 |
| [Web 应用 #116](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/shell.html) | 在浏览器中创建、读取、下载，已有三语、清单、图标、离线缓存和检查工具 | 状态由实测支持。明确首次需要获取资源、存储被清除的影响。实际安装体验未验 |
| [Windows #116](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/godot/VDCodePrompt/scripts/main_redesign.gd#L200-L243) | 界面语言选择、创建、读取、简洁与高级检查，界面显示 VisualData 0.1。原始 PCK 在本机加载 | 对齐 VDCode 身份、帮助和版本，保留拖入和显式粘贴，增强键盘与窗口适配 |
| [帮助与支持](https://github.com/114qq/VisualData/blob/c8a3604ddac28fe4b32bb7d7508370fab58277f1/launch/content/en/feedback.html) | 站点有反馈入口，[#119 验收单](https://github.com/114qq/VisualData/blob/1e7a091382797e8e4b34b7d6e25aaa0c6589070a/qa/owner-116/OWNER-QUICKSTART.md) 属于所有者流程 | 统一“帮助”入口，按故障提供下一步。普通反馈只需版本、动作和脱敏现象，安全报告另走私密渠道 |
| 微信小程序 | 无本轮交付，按所有者安排暂停 | 不展示可用入口，不对平台能力下结论 |

**第一次使用。** 在介绍站看懂“一张 PNG 可装入最多 3,313 字节的明文，分享时请发送原图”。想直接试用的人应能区分 Web 与 Windows。当前只有本地预览路径，用户可按 [#119](https://github.com/114qq/VisualData/blob/1e7a091382797e8e4b34b7d6e25aaa0c6589070a/qa/owner-116/OWNER-QUICKSTART.md) 核对和解压 #116。先用公开的 hello.txt 通过文件入口生成，待回读核对成功再保存 PNG。到另一端读取、检查字节数与摘要并另存，按原扩展名恢复。若打不开，先要原图，再查格式、容量与故障说明。截图可能损坏载体。

**再次使用。** 保留界面语言，默认不记录最近文件。直接选创建或读取。选择“读取”后打开或拖入原图，查看验证结果。对二进制资料可用高级检查比对原件。保存失败应能在同一次有效结果上重试。新输入、取消或校验失败不得误导用户保存旧内容。需要反馈时能看到版本和本次操作名称，无需提交原件。

## 缺口与验收

P0 表示可能导致错误承诺、隐私风险或阻止分发。P1 影响用户完成主流程或理解当前状态。P2 为后续改进。优先级为工程判断，未做真实用户研究。

| 优先级与证据 | 当前行为与目标模式 | 建议和验收 | 主要风险 |
|---|---|---|---|
| P0 [Web 缓存](evidence/probe-01.txt) | 缓存丢失仍显示可离线。状态应可由当前资源验证 | 复现上述失败，补缺项、异常、完整集和离线重开测试。确认不重复请求大文件 | 旧 worker 无回复，检查超时拖慢启动 |
| P0 [窄屏](screens/web-initial.png) | 中文 390 × 844 下输入从 y=298 开始，明文提示从 y=1126 开始。风险说明应先于输入 | 创建输入前给出“明文，勿放入密码。每张最多 3,313 字节”。三语 320/390、200% 缩放、键盘巡查 | 提示过长会挤走主动作 |
| P0 [来源与分发](https://github.com/114qq/VisualData/pull/112) | 155 条仍待审，Actions 归档会过期 | 逐组件取证、确认版本与试用范围。到期或撤回的下载必须有明确状态。专业审查与所有者授权独立记录 | 把项目许可或签名当作全部授权 |
| P1 [首页动作](https://github.com/114qq/VisualData/blob/c8a3604ddac28fe4b32bb7d7508370fab58277f1/launch/content/zh-CN/index.html) | 两按钮去 start.html 的锚点，文字像直接启动 | 在未开放时写“Web 使用说明”“Windows 试用说明”。开放后给真实入口和大小。两语测试目标及过期状态，首页不得获取 WASM | 未获批链接、历史下载失效 |
| P1 [桌面](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/godot/VDCodePrompt/scripts/main_redesign.gd#L214) · [网页](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/shell.html#L9) | 站点 VDCode，应用 VisualData。缺少同处可查的产品版本与帮助 | 统一主品牌，添加“关于与帮助”和首次可关闭提示。三语检查版本来源、焦点返回及不重复打断 | 构建号写死，窄窗口拥挤 |
| P1 [启动](screens/web-early.png) | 延迟 index.js 时先出现没有文字的操作区域 | 初始 HTML 给可感知的启动说明和故障路径，准备就绪才启用操作。阻断脚本时不可显示成功 | 提前承诺离线，重复宣读 |
| P1 [可访问性](evidence/contrast.txt) | 浅背景上 Web 占位文字约 3.65∶1，焦点外框约 2.32∶1。中日文的语言控件仍叫 Language | 分深浅背景定义焦点色，本地化名称，检查 320 像素、Tab、焦点遮挡、缩放和非颜色状态 | 截图不能代表读屏器或完整对比度评估 |
| P1 [保存与恢复](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/ci/preview/ACCEPTANCE.md) | 现有读回和拒绝路径已覆盖部分自动化，真实选择器、低磁盘与物理设备仍缺 | 保存动作区分“已验证”和“已写入”。用隔离故障注入测试拒绝覆盖、磁盘不足和迟到结果。保留原文件 | 浏览器下载取消通常无法向应用确认 |
| P1 [服务更新](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/worker.js) | 有版本缓存，安装预取、激活清旧。缺少带活动输入的迁移验证 | 只在安全时点提示新版，用户确认后切换。模拟旧标签、新标签、回退、配额失败，禁止自动丢弃编辑中数据 | 跨版本混用、刷新丢失内容 |
| P2 [支持](https://github.com/114qq/VisualData/blob/c8a3604ddac28fe4b32bb7d7508370fab58277f1/launch/content/en/feedback.html) | 帮助、下载和问题模板分散 | 把常见错误与本地帮助互链，用户主动打开外部入口。离线可读基础步骤。禁止收集私有样例 | 将敏感内容送到公开问题区 |

## 建议顺序与回归矩阵

1. 先处理 Web 离线误报和输入提示。桌面并行限定在版本、帮助、欢迎和界面状态。各自以 #116 为对照，保留所有现有编解码处理路径。站点按 #102 内容对应到 #116 的构建差异。
2. 分别跟进安装维护决策、双语导航、支持与更新。发布工程单独评估版本源、物料清单、来源证明、升级及回退，所有未经批准的分发路径保持关闭。
3. 后续以用户反馈决定是否需要批量和团队工作流。微信、收费、账号、自动更新和技术格式变更均不进入此次改动。

| 复核场景 | 已有记录 | 仍需验证 |
|---|---|---|
| Web 与 Windows 互读 | [#121 两组本机软件检查](https://github.com/114qq/VisualData/pull/121) 覆盖空文件、二进制、混合 BOM 与换行、3,313/3,314 边界、损坏载体和部分取消流程 | 每次改动重跑，增加纯 Unicode、CRLF 单项和两端原生选择器。检查迟到结果、保留原件及取消后重选 |
| 布局与操作 | [#102 42 组布局](evidence/site-check.txt)，本轮 Web 三语五宽度无文档横向溢出。桌面为 1000 × 720 | 真实 100/125/150% DPI、键盘、读屏、200% 缩放和真实手机，检查保存与帮助可达 |
| Web 启动与恢复 | [普通离线与冷加载](https://github.com/114qq/VisualData/pull/121)、本轮缓存缺失反例 | 旧缓存、新版本、部分驱逐、权限拒绝、离线首次和再次打开，三个引擎分别记录 |
| 文件与发布 | [#119 快速验收](https://github.com/114qq/VisualData/blob/1e7a091382797e8e4b34b7d6e25aaa0c6589070a/qa/owner-116/OWNER-QUICKSTART.md)，实际用户验收仍待填 | 隔离低磁盘故障、权限拒绝、重复启动、回滚、过期链接与撤回、按渠道复核包与来源 |

[本地传输基线](https://github.com/114qq/VisualData/blob/c3ea744eb6f99616c213ed7125eb90f8b8cb2062/qa/size-116/README.md) 为同机回环 21 个响应正文，Brotli 8,004,931 字节、gzip 9,800,131 字节。暂以约 8 和 10 MiB 观察回归，保留原始字节数及请求次数。公网性能待测。[内存归因](https://github.com/114qq/VisualData/pull/120) 的进程树 USS 增量与 WASM 长度另列。只在同版本对照和完整回归后考虑自定义模板。
