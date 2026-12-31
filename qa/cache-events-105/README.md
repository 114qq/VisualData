# #105 A · Web 启动期间的缓存状态

[认领](https://github.com/114qq/VisualData/issues/105#issuecomment-8246634453) · [#124 审查](https://github.com/114qq/VisualData/pull/124#pullrequestreview-6571148712) · [固定基线](https://github.com/114qq/VisualData/commit/88a29f58408028cf6d00018b79f81d2f1fa28894) · [环境、命令和文件摘要](manifest.json)

## 重现和修复

[旧版](evidence/before-01.txt)在首次缓存查询返回前漏掉了全部四类事件。还有一处独立条件，旧回调要求 Godot 已提供调用接口，单独提前挂监听器仍会在初始化时丢事件。现在[先订阅，再查缓存](../../web/static/app.js)，查询不依赖 Godot 回调。已有递增序号挡住迟到的旧结果，继续核对控制页面的 worker 身份。引擎启动失败仍优先显示启动错误。

[确定性测试](test_events.py)直接运行页面脚本与真实 [MessageChannel](https://developer.mozilla.org/en-US/docs/Web/API/MessageChannel)，控制引擎、worker、可见性和网络状态。首次消息未答复时触发 [controllerchange](https://developer.mozilla.org/en-US/docs/Web/API/ServiceWorkerContainer/controllerchange_event)、online、offline 或恢复可见。第二条消息送达才释放相反的旧响应。测试要求两次查询的对象、启动顺序和最终标记正确。四个场景在 [Chrome](evidence/after-chromium-01.txt)、[Firefox](evidence/after-firefox-01.txt)、[WebKit](evidence/after-webkit-01.txt) 均通过。复跑时从根目录执行 `python -B qa/cache-events-105/test_events.py chromium`，另两个参数为 firefox、webkit。

## 用户实际看到什么

[三语状态与说明](../../web/shell.html)通过 [aria-describedby](https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Reference/Attributes/aria-describedby) 和悬停提示说明范围。中文显示“离线缓存条目齐全”，英文与日文同步修改。检查范围限于资源 URL 条目，不读取或散列 WASM，不验证缓存响应状态、MIME 或内容。不改动 worker、缓存策略、引擎、协议或依赖。[使用说明和状态表](../../web/README.md)列出首次联网、页面可用但缓存缺失、静默驱逐、非实时检查和无自动修复等情况。

## 实际导出与互读

[Godot 导出日志](evidence/build-01.txt)包含四项原生脚本、24 份 Python → Godot 和 8 份 Godot → Python PNG。生成的 37,700,666 字节 WASM 与 [#124 基线](https://github.com/114qq/VisualData/blob/88a29f58408028cf6d00018b79f81d2f1fa28894/qa/web-polish-105/evidence/build-02.txt) 哈希一致。静态文件合计 38,259,995 → 38,260,746 字节，逐文件 gzip 6 合计 9,702,384 → 9,702,691 字节。差值 +751 和 +307 字节，包含两次导出的 PCK 与 worker 差异。这里计的是静态文件，浏览器实际请求另见日志。

| 引擎 | 正常首启与停服刷新 | 桌面与窄屏互读 | 旧版升级、首次无网、清除缓存 |
| --- | --- | --- | --- |
| Chrome | [日志](evidence/browser-chromium-01.txt) | [桌面](evidence/chromium.json) · [窄屏](evidence/chromium-mobile.json) | [升级](evidence/upgrade-chromium-01.txt) |
| Firefox | [日志](evidence/browser-firefox-01.txt) | [桌面](evidence/firefox.json) · [窄屏](evidence/firefox-mobile.json) | [升级](evidence/upgrade-firefox-01.txt) |
| WebKit | [日志](evidence/browser-webkit-01.txt) | [桌面](evidence/webkit.json) · [窄屏](evidence/webkit-mobile.json) | [升级](evidence/upgrade-webkit-01.txt) |

六组均用 #116 原 Windows 程序进行合成数据互读。三语标记、说明关联、首屏警告与水平溢出检查通过。每组正常首启在服务器观察到一次 WASM 请求，往返过程没有新增请求。升级从 #116 开始，保留旧标签的合成输入，关掉旧标签后加载新缓存。另测停止回环服务器后的刷新和无缓存首次打开的预期失败。保留 Firefox WASM 弃用与 WebKit 扩展警告。

[原日志摘要](evidence/origin.json)对应本地文件。提交版仅处理机器路径、换行和行尾空白。没有进行真实手机、实体断网、辅助技术或系统配额自动驱逐验收。请独立复核控制器切换与较新结果先到的反例。#126 的启动等待改动基于同一 #124，尚未合并，两条分支集成时需要再次跑两组启动回归并更新 #126 对旧英文状态的断言。
