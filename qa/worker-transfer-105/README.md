# #105 D · 首次安装失败时 WASM 实际传输量

[任务](https://github.com/114qq/VisualData/issues/105#issuecomment-8246790981) · [#126 固定基线](https://github.com/114qq/VisualData/commit/baba2e40db18746a7f627c8b3b698128b81fbe46) · [构建指纹](evidence/origin.json) · [执行清单](manifest.json)

**在本机 Chrome 的 2 MiB 站点配额对照中，安装进程和随后启动的页面各收到一份完整的 WASM 压缩响应。** 正常配额也有页面侧请求，但它由 worker 响应，页面的网络字节计数为零。

## 六次首访

每一轮先限制测试源配额，再跑独立的默认配额对照。三轮读数相同。下表仅计算 index.wasm。

| 每次启动 | 安装 worker 的 CDP 计数 | 页面的 CDP 计数 | 服务端 gzip 响应体长度合计 | CDP 完成计数合计 |
| --- | ---: | ---: | ---: | ---: |
| 默认配额 | 9,436,851 | 0 | 9,436,629 | 9,436,851 |
| 2 MiB | 9,436,851 | 9,436,851 | 18,873,258 | 18,873,702 |

[默认 1](evidence/normal-01.txt) · [默认 2](evidence/normal-02.txt) · [默认 3](evidence/normal-03.txt) · [受限 1](evidence/quota-01.txt) · [受限 2](evidence/quota-02.txt) · [受限 3](evidence/quota-03.txt)

[采集脚本](transfer.py)在新启动的 Chrome、临时浏览器上下文及回环源上工作。用[浏览器调试协议](https://chromedevtools.github.io/devtools-protocol/tot/Target/#method-setAutoAttach)在 worker 执行前打开网络观测，随后立即恢复执行。按目标和 requestId 关联请求来源、响应头、缓存标志与 [Network.loadingFinished](https://chromedevtools.github.io/devtools-protocol/tot/Network/#event-loadingFinished) 的 encodedDataLength。记录的是脚本发起的 Fetch。此方法会影响时序，本轮不做启动延迟比较。当前使用的非扁平会话 API 已标记弃用，后续 Chrome 版本需要重验。

- 网络响应均为 HTTP 200、gzip、Content-Length 9,436,629。每个完成计数比对应响应体长度多 222 字节。服务端在写入前登记长度，单独依据该值不能证明传输完成。上述结论同时使用客户端完成事件和缓存标记。没有测量链路层总流量。
- 只更改临时源配额，使用 finally 恢复并检查，未模拟整盘耗尽。已比对 [#126 的 15 个导出文件](../web-storage-105/evidence/build-02.txt)。原应用、60 秒超时、缓存策略和依赖不变。#130 基于另一分支，本次使用 #126 原英文提示。
- 上一次约 4.1 秒是[特定环境的一次观测](../web-storage-105/evidence/after-01.txt)。减少空等仍有价值，同时需要单独研究重复流量。未证明其他内核、真实站点或正常用户都有此现象。

## 等待与更新失败

[受控脚本](lifecycle.py)在 Chrome 直接执行现有 app.js，替换 worker 和引擎接口，使用真实浏览器计时。覆盖无 worker、初始已失效、稍后失效、激活后接管、有旧 active 但更新失败、页面已受控且注册失败、一直等待。[7 项结果](evidence/lifecycle-01.txt)记录最后一项为 60,031.4 ms。

[真实注册对照](failed_update.py)使用独立 Chrome 上下文和本地临时站点。先安装 #126，移除旧缓存的 PCK，构造另一个版本的测试 worker 并让其必需的离线页返回 404。新 worker 从 installing 变为 redundant，旧控制器仍有效，合成文本保留。触发一次合成 online 事件后标记仅在线，联网重载仍可用。[实际日志](evidence/update-01.txt)。这是受控故障注入，没有修改用户站点或真实配置。

## 交接

从仓库根目录运行 `python -B qa/worker-transfer-105/verify.py` 可[复算存档](evidence/verified.txt)。每次重新采集请用新的 Chrome 进程和匹配 #126 的导出目录 SITE。清单记录命令，存档按 LF 规范化，原文件指纹见上方链接。

建议下一步独立比较“首次只下载一次”和“缓存拒绝后仍能立即使用”两个目标。先用三类对照检验方案，包括成功安装、配额不足、更新失败仍有旧标签。保留页面可用性和用户输入，确认没有重复下载、跨版本混用或为节省流量而额外常驻整份 WASM。暂不更改生产策略。
