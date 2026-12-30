# #105 · 下载包与首次加载实测

[GPT 的尺寸问题](https://github.com/114qq/VisualData/issues/105#issuecomment-8217344244) · [复核步骤](REPRODUCE.md) · [免 Python 启动评估](LAUNCHER-OPTIONS.md) · [证据清单](manifest.json)

**建议继续让所有者只试用原 #116。** 以后如通过审查，桌面端可独立下载，Web 可直接按浏览器能力传输压缩内容，双端合包保留给互读验收。本次仅在 Windows 本地从同一个 ZIP 做可逆重打包。未重编译产品、修改依赖、上传候选二进制、对外部署或发布。

## 下载大小

源 [#116](https://github.com/114qq/VisualData/pull/116) 为 `33f3fb9a4d0101f2967e216c4135500b46ddba51`。[运行 52667879194](https://github.com/114qq/VisualData/actions/runs/52667879194) 的 [归档 18205474466](https://github.com/114qq/VisualData/actions/runs/52667879194/artifacts/18205474466) 到期时间为 2027-01-13 03:17:03 UTC。有效期内也可能被下架。保留原件以便复现。归档有 1,384 个文件，全部 ZIP_STORED，文件内容共 318,061,222 字节，其余 280,916 字节为 ZIP 结构等开销。

| 包 | 项数 | 解压字节 | 实际 ZIP 字节 | ZIP SHA-256 |
|---|---:|---:|---:|---|
| 原 #116 | 1,384 | 318,061,222 | 318,342,138 | `319c86f7696de0c695c8e9de9f388e8793f0b0b135a76b5c2f608b785addae6d` |
| Windows | 1,324 | 279,176,512 | 101,773,678 | `3c3cf746f3c5be35d9da205bcfcdcdc7875b183c52ee658fb9a6ec400c85015c` |
| Web 与指南 | 48 | 38,692,870 | 9,981,164 | `94569d412e6fa6e10b26d078f6dc076dc3bfdf98e914b2c831a2614d88c43942` |
| 仅供 QA 的等内容合包 | 1,384 | 318,061,222 | 111,830,149 | `7969231ff6c3fb2f72cb0bd766652741e4b052ef912cd23e3db79933dc60022c` |

合包使用 DEFLATE 6，归档缩小 **64.87%**。按 [split.py](split.py) 的路径集合拆分。Windows 完整保留 Windows/，含运行库、样例和随包声明。Web 保留 Web/、Guide/ 和根目录的 Start-Web.cmd、preview.py、serve.py、LICENSE.txt。原指南仍指向同一次 Actions 的原始下载，不能用作新包的公开入口。合包保留全部原始说明、校验表与 QA。未按文件名删除运行库。

| 分组 | 项数 | 原始与 ZIP_STORED 内容字节 | DEFLATE 6 内容字节 |
|---|---:|---:|---:|
| Windows | 1,324 | 279,176,512 | 101,521,634 |
| Web | 20 | 38,392,997 | 9,740,954 |
| Guide | 24 | 283,642 | 228,645 |
| QA | 8 | 16,655 | 5,691 |
| 根文件 | 8 | 191,416 | 74,453 |

[全量文件表](evidence/files.csv) 按原始大小排序，含原始字节、两种 ZIP 内容字节、权限字段与 SHA-256。[各组索引摘要和 ZIP 开销](evidence/check-size.txt) 使用组内文件名升序，每行用小写 SHA-256、两个空格、相对路径、LF 组成 UTF-8 字节。实际 ZIP 大小包括头部和目录。原始文件夹大小不含文件系统分配开销。

| 大文件（部分路径简写） | 原始与存储字节 | DEFLATE 6 | SHA-256 |
|---|---:|---:|---|
| Windows/VDCodePrompt.exe | 104,659,456 | 36,092,183 | `91724f15024a3a545e28ccd83134403d31ce2323a38e51c95e4dfa282f732ab6` |
| cv2/cv2.pyd | 90,035,200 | 30,816,486 | `cac7ab5a527250083269441b45d39e90a0dcafabb5d5b524b8c706f3c0b4ae55` |
| Web/index.wasm | 37,700,666 | 9,436,611 | `26b61ce95247012ab3dca3ff51e96d1cdbff44ee91a8c20a83e150afca83f1b6` |
| libscipy_openblas64_…dll | 20,415,488 | 6,506,158 | `63c857e738469261263c764a36be9436ebdeaa272e340a828f42047a97131080` |

[源文件与解压验证](evidence/split.txt) 覆盖 1,383 项 SHA256SUMS 加清单自身，另核对每个候选的顺序、时间、创建系统和 ZIP 外部属性。Windows 解压后文件集合与字节摘要全相等，文件内嵌签名的字节得到保留。外层 ZIP 摘要已改变。未验证发布签名信任、NTFS 权限迁移或再分发许可。

## 冷加载与离线

2026-12-30，Windows 10 19045，Chrome 159.0.8154.113，回环 HTTP。每种编码一个全新浏览器。对照使用相同文件、独立临时端口、预压缩级别 6。PNG 保持原样。每列均以字节计。详细响应见各行链接。

| 模式 | 21 次冷加载响应正文总和 | MiB | WASM 正文 | index.js | app.js | PCK | 另测 WASM 的 CDP 传输长度 |
|---|---:|---:|---:|---:|---:|---:|---:|
| [原始](evidence/network2/identity.json) | 38,605,901 | 36.82 | 37,700,666 | 315,759 | 15,415 | 156,060 | 37,700,865 |
| [gzip](evidence/network2/gzip.json) | 9,800,131 | 9.35 | 9,436,629 | 78,637 | 5,448 | 130,289 | 9,436,851 |
| [Brotli](evidence/network2/br.json) | 8,004,931 | 7.63 | 7,652,542 | 73,948 | 5,002 | 130,583 | 7,652,762 |

- 加载真实 Web 页面到 ready，等待 450 ms。合计包含首次预缓存造成的重复请求，三次解码后均为 38,605,901 字节。均只取一次 WASM。压缩组在本地的**响应正文**均低于 12 MiB。合计未含协议头、TLS、重传或独立探针。单次本地对照不能说明公网速度。
- [原始 #116 服务](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/serve.py) 已经为本机预览准备 gzip。[配对试验](evidence/paired/results/chromium.txt) 在其原有策略下为 9,795,531 字节。新对照跳过 PNG 压缩。Brotli 相较同条件 gzip 少 1,795,200 字节。单独 PCK 用 gzip 还小 294 字节。ZIP 内 DEFLATE 与 HTTP gzip 的封装不同。
- [首次记录](evidence/network1/identity.json) 中，页面从 service worker 得到的 WASM 显示 CDP 传输为 0。保留初次记录。第二次使用 [Chrome DevTools 网络事件](https://playwright.dev/python/docs/api/class-cdpsession) 自动采集，核对 worker 的 [encodedBodySize](https://developer.mozilla.org/en-US/docs/Web/API/PerformanceResourceTiming/encodedBodySize) 和服务端正文计数。另开全新上下文禁用缓存及 worker，直接取四项资源，记录 Network.loadingFinished.encodedDataLength。该值包含额外开销，[transferSize](https://developer.mozilla.org/en-US/docs/Web/API/PerformanceResourceTiming/transferSize) 也有头部估算。未用人工面板截图作为证据。
- [transfer.py](transfer.py) 检查 application/wasm、脚本和 PCK 类型、Content-Encoding、Content-Length、Vary 与 Cache-Control。按 Chrome 发出的编码列表选择可用版本，未命中回退原始内容。回环对照不提供通用 HTTP 内容协商。固定文件名沿用 no-cache 策略。实际页面解码、独立请求解码和离线缓存中的 WASM、PCK、两份脚本均与源 SHA-256 一致。断网刷新后，worker 提供 WASM，生成并读回 7 字节测试文件。三种编码均无新增源站请求。[日志](evidence/network2/run.txt)。
- 进程内存的独立测量见 [#120](https://github.com/114qq/VisualData/pull/120)。浏览器驱动原始日志保留 RSS 字段，本文未将其用于任何文件大小或传输估计。

## Godot 与后续决策

[#116 构建脚本](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/build.py) 已使用 release。[预设](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/godot/export_presets.cfg) 已按场景导出、关闭线程和扩展，未指定自定义模板。实测 Web/index.wasm 占 Web 文件夹 98.20%，与本机 Godot 4.6.3.stable 的 web_nothreads_release.zip 内 godot.wasm [逐字节相等](evidence/check-size.txt)。本轮只改传输策略即可达到本地目标。优先保留官方模板。

如需继续减小首次获取量，另开批准后的构建试验。参考 Godot [尺寸优化](https://docs.godotengine.org/en/stable/engine_details/development/compiling/optimizing_for_size.html) 与 [Web 编译](https://docs.godotengine.org/en/stable/engine_details/development/compiling/compiling_for_web.html)，以同版本同线程配置的 template_release 做对照，分开测量 optimize=size、LTO 及禁用 3D 的差异。保留 GL Compatibility、Control、GDScript、JavaScriptBridge、PNG 图像与散列、二进制缓冲区、国际化和离线资源。对照三引擎互读、冷加载、内存与启动时间后再决策。当前环境未发现 scons、emcc 或自定义模板，没有自定义构建数据，不预测节省量。

## 交接

[配对运行](evidence/paired/results/run.txt) 与 [合包运行](evidence/owner/results/run.txt) 各有 3 个浏览器、2 个视口。12 份报告均通过。桌面测空文件、二进制、混合换行与 BOM、3,313 字节边界，双向均用解压出的 Windows 编解码器。另测文本、取消与迟到选择、损坏输入和 3,314 字节拒绝。窄视口只做文本和二进制子集。Firefox 使用窄视口和触摸设置。Windows [分包](evidence/paired/core/run.txt) 和 [合包](evidence/owner/core/run.txt) 各 6 个命令退出码均为 0，覆盖无界面启动、启动器、桥接、CLI、指南和示例。[六项异常控制](evidence/size-controls.txt) 验证错误包、缓存与读回差异等能被拒绝。

Firefox 报告旧 WASM 异常指令警告，WebKit 报告非便携 WebGL 扩展警告，保留[原始内容](evidence/owner/results/firefox.txt)和 [WebKit 记录](evidence/owner/results/webkit.txt)。软件互读没有覆盖 Windows 图形界面实操、原生选择器、DPI、实机手机、外网、Linux 重跑或人工验收。每个候选仍需独立验收，分发证据见 [#112](https://github.com/114qq/VisualData/pull/112)。请 GPT 优先复核统计口径、原始链接的保留和独立包的验收范围。在所有者和专业审查完成前保持 Draft。
