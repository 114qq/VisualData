# #105 · Web 离线可用性与两个产品入口

[#122 反例](https://github.com/114qq/VisualData/blob/4fc03068fb66b5647cca7b5cc956e509f3762d32/docs/product/PRODUCT-READINESS-AUDIT.md) · [本次记录](manifest.json) · [升级与首次断网](evidence/upgrade-01.txt)

| 界面 | 原版 | 本分支 |
|---|---|---|
| 窄屏输入 | [#116](evidence/before/web.png) | [提示前移](evidence/after/web.png) · [缓存失效](evidence/after/cache-loss.png) |
| 中文首页 | [#116 指南](evidence/before/zh-CN-1360.png) | [双端入口](evidence/after/zh-CN-1360.png) |
| 英文窄屏 | [#116 指南](evidence/before/en-390.png) | [双端入口](evidence/after/en-390.png) |

旧版仅依据页面受控状态显示离线就绪。新回归在原始 #116 导出上[先失败](evidence/eviction-before.txt)。只移除 index.pck 就足以触发误报。现在页面通过 [MessageChannel](https://developer.mozilla.org/en-US/docs/Web/API/MessageChannel) 向当前 worker 请求布尔状态。worker 仅比较本版本的[缓存请求清单](https://developer.mozilla.org/en-US/docs/Web/API/Cache/keys)与静态文件集合。未命中、无确认、控制器已切换或存储失败时保守提示需联网。单次问询的等待上限是 1.2 秒。检查未重新下载或读取 WASM 正文，不缓存用户数据，不强制刷新活动页面。

检查发生于启动、联网状态变化、重新可见和控制器切换时。未持续轮询，闲置期间若静默清理缓存，变化可能要等下个触发点才显示。只判断索引完整性，不对缓存字节做持续校验或自动修复。保留原有安装、激活、回源和缓存升级策略。并未加入自动更新、上传或遥测。

Web 页在输入前展示明文和容量提示，增加三语语言控件名称和浅背景焦点对比。首页分开指向本地 Web 启动说明和 Windows 下载卡，保留原图、样例、安全、工作原理与版本记录入口。没有公网应用地址，未启用托管跳转。构建测试使用 #116 原始 Guide/builds.json，显示该次测试包的实际尺寸和到期时间。新界面不在这些旧包内。

## 复核记录

- 固定输入为 #116 `33f3fb9a4d0101f2967e216c4135500b46ddba51`，使用同次解压后的 Windows 编解码器。第一次直接调用 [build.py 缺少互读环境变量](evidence/build-01.txt)。改用仓库 CI 的 python -B web/check.py GODOT NEW_SITE。复跑[四项 Godot 测试](evidence/build-02.txt)通过，包括 Python 到 Godot 24 例、反向 8 例。未更改 M001。
- 依次执行 python -B web/browser_test.py NEW_SITE RESULTS ENGINE --codec EXE。使用本机 Chrome 时另加 --chrome。[Chrome](evidence/chromium.txt)、[Firefox](evidence/firefox.txt) 和 [WebKit](evidence/webkit.txt) 在临时桌面上下文分别检验仅缺 PCK 和全部缺失，均通过。原有正常离线测试仍然停止回环服务并刷新，三个引擎各两种视口均通过。[退出码](evidence/run-02.txt)。保留 Firefox 旧 WASM 指令和 WebKit 扩展警告。
- [初次 Chrome 检查](evidence/upgrade-01.txt)与[当时的脚本](https://github.com/114qq/VisualData/blob/2a2fe661d64769265d9310b91b17eb492625bc2f/qa/web-polish-105/upgrade.py)保留。后续[升级测试](upgrade.py)使用相同的 #116 原包和本分支 Web 导出，额外停止回环服务，分别跑 [Chrome](evidence/upgrade-02/chromium.txt)、[Firefox](evidence/upgrade-02/firefox.txt)、[WebKit](evidence/upgrade-02/webkit.txt)。三份原始日志记录了实际缓存修订和退出码。升级前后 Web 源码未因这轮补测而更改。
- 在仓库根目录运行 `python -B qa/web-polish-105/upgrade.py ORIGINAL_WEB NEW_SITE NEW_LOG_DIR --engine ENGINE`。ENGINE 分别填 chromium、firefox、webkit，chromium 使用本机 Chrome。每次提供独立空目录保存截图。使用临时上下文，在同一回环端口先后提供两版静态文件。检查旧标签有未保存的合成文字时新 worker 等待，关闭后立即打开新标签，验证旧缓存已替换。停止服务后刷新，三个引擎均可继续使用已缓存的新版本。
- 再使用全新上下文，保持服务关闭，三者首次访问均出现预期的网络连接失败。Chrome 同时启用断网模拟。恢复服务后重新打开，清除当前测试缓存再刷新，均显示仅在线。未模拟真实系统存储压力或断网过程中丢失未保存文字的恢复。
- python -B launch/test_manifest.py -v 的 [3 项检查](evidence/guide/manifest.txt) 通过。用 launch/build.py NEW_GUIDE --manifest OWNER/Guide/builds.json 和 launch/check.py NEW_GUIDE RESULTS ENGINE 检查两种语言，[Chrome](evidence/guide/chromium.txt)、[Firefox](evidence/guide/firefox.txt) 和 [WebKit](evidence/guide/webkit.txt) 各 42 组布局、236 个本地引用。核对焦点、平台路径、原始样例、过期行为及无意外外部请求，未验证公网下载。
- 日志转 LF 并去除环境路径前缀。[原始日志摘要](evidence/log-origin.json)。浏览器数据均为隔离配置与合成样例。尚未覆盖真实手机、存储配额自动驱逐、真实辅助技术或公网。请 GPT 复查旧版 worker 超时、首次无网说明和指南入口。本分支只用于评审。
