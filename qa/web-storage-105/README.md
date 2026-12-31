# #105 · Web 离线安装失败后的在线启动

**固定基线 #124，2026-12-31。** 只改 [app.js](../../web/static/app.js) 的首次接管等待逻辑。没有改动原始 #116、导出模板、M001、缓存内容或文件处理路径。使用临时回环服务与公开合成内容，不涉及真实用户文件或实体手机。

## 复现与修复

当缓存安装失败，注册请求可能已经返回，但页面不会获得 controller。原实现只等 controllerchange 或 60 秒计时器。Chrome 中观察到第 406 毫秒时安装已进入 redundant，页面在 63,906 毫秒时可用。输入和输出仍然一致，原版因等待过长而未通过新增检查。

修复后，正常安装继续等待接管。安装 worker 已失效或注册下没有可等待的 worker 时，立即继续检查并尝试在线启动。监听器与定时器同时清理。已受控页面仍在后台尝试更新。对于安装既未成功也未明确失败的情况，保留原 60 秒上限。此改动不会修复已经丢失的缓存，也不能保证用户首次断网可用。

| Chrome 159，Windows 10 x64 | 页面就绪 | 从失效到就绪 | WASM 请求数 | 核对 |
|---|---:|---:|---:|---|
| [基线，2 MiB](evidence/before-01.txt) | 63,906 ms | 63,500 ms | 2 | 时间检查失败，字节一致 |
| [修复，2 MiB](evidence/after-01.txt) | 4,094 ms | 3,547 ms | 2 | 仅在线，字节一致 |
| [控制组，只换 app.js，2 MiB](evidence/single-01.txt) | 2,531 ms | 2,250 ms | 2 | 仅在线，字节一致 |
| [基线，正常配额](evidence/normal-01.txt) | 4,500 ms | — | 1 | 离线可用，字节一致 |
| [修复，正常配额](evidence/after-normal-01.txt) | 4,172 ms | — | 1 | 离线可用，字节一致 |

计数来自本地服务器的请求记录。安装失败和在线回退可能各请求一次 WASM，不能据此断言两个响应都完整传输。没有通过改动超时、预先收集用户存储容量或改变离线策略来降低延迟。

[导出比较](evidence/compare-01.txt)按 web/build.py 重算了两个修订，核对 15 个文件。两次导出的 index.wasm 相同，app.js 与生成的 worker 版本不同。另有 156,060 字节的 index.pck 中 20 个字节不同，原因尚未确定。为隔离这一差异，在另一个本地临时目录只用修复后的 app.js 替换基线副本中的同名文件，逐一核对其余 14 项不变，再用全新配置、独立端口及 2 MiB 配额重测。这个控制组保留旧 worker 标识，仅用于故障归因，不能作为版本或缓存升级样本。后面的升级和回归均使用完整新导出。

## 范围与方法

- 基线为 [#124 的 88a29f58408028cf6d00018b79f81d2f1fa28894](https://github.com/114qq/VisualData/commit/88a29f58408028cf6d00018b79f81d2f1fa28894)，试用包仍为 #116。单独检出该提交和候选分支，各从仓库根目录运行 `python -B web/check.py GODOT SITE`，输出目录不要混用。复用了此前 [#124 的本地导出和构建日志](https://github.com/114qq/VisualData/blob/88a29f58408028cf6d00018b79f81d2f1fa28894/qa/web-polish-105/evidence/build-02.txt) 作为本次对照。
- [first_load.py](first_load.py) 用 [Playwright CDP 会话](https://playwright.dev/python/docs/api/class-cdpsession) 在全新 Chrome 上设置[指定源的配额](https://github.com/ChromeDevTools/devtools-protocol/blob/master/pdl/domains/Storage.pdl)。核对实际生效的字节数并监听安装状态。每次使用独立回环端口和新配置，在 finally 中还原配额。不改变用户浏览器设置，不占满磁盘。
- 依次运行 `python -B qa/web-storage-105/first_load.py SITE NEW_DIR CODEC --limit 2097152` 与 `--limit 0` 的正常容量对照。CODEC 指向 #116 的 Windows 编解码器。沿用浏览器用例的公开合成字符串，生成、下载、Windows 解码、Web 重新选择并导出，对比字节与摘要，检查此过程没有新增回环请求。
- 计时自浏览器导航前开始，至页面的 `body[data-ready=true]` 可见，排除启动浏览器和本地服务器的时间，包含引擎启动。配额用例从观察到 worker 失效至可操作限时 20 秒，用于捕获原有一分钟等待。正常对照要求离线可用且仅一次 WASM 请求。单次本地观测不能代表实际网络或其他设备性能。
- [missing_shell.py](missing_shell.py) 在独立目录复制应用资源，故意略去 `index.offline.html`，服务启动时将文件读入内存。原始导出保持完整。使用 `python -B qa/web-storage-105/missing_shell.py SITE NEW_DIR CODEC`。本地启动检查限时 30 秒。此项验证静态文件缺失时的在线回退，Firefox 和 WebKit 没有使用 Chrome 配额接口。
- 以上命令的 NEW_DIR 每次使用新路径。安装状态以 [ServiceWorker.state](https://developer.mozilla.org/en-US/docs/Web/API/ServiceWorker/state) 为依据。redundant 也可能来自替换，不能单凭此状态向用户诊断「磁盘已满」。正常更新仍交由现有缓存生命周期处理。

## 构建、失败与复跑记录

- [JavaScript 语法检查](evidence/syntax.txt)通过。首次 [web/check.py](evidence/build-01.txt) 在隔离配置中缺 Web 模板，退出 1。把本地 Godot 4.6.3 对应的 web_nothreads_release.zip 放入测试配置下同版本的 export_templates 目录。[复跑](evidence/build-02.txt)完成原生测试、导出、24 个 Python 到 Godot 和 8 个反向 PNG 对照。实际使用的模板摘要见[执行清单](manifest.json)。
- 首次缺备用页测试在 [Chrome 点击超时](evidence/missing-01.txt)，另一次[常规 Chrome 首启也超时](evidence/regression-chromium-01.txt)。记录期间主机时钟出现大段跳变，无法据此确定超时根因。用同一份候选导出、同一测试与原超时设置，另建输出目录重跑。两轮都保留。
- [缺备用页复跑](evidence/missing-02.txt) 的 Chrome、Firefox、WebKit 分别在 2,344、2,094、2,454 ms 后进入仅在线，三次生成、Windows 解码和 Web 读回结果一致。Chrome 对应的回环服务器仍记录两个连接中断 WinError 10053，原因未独立确定。未删除异常堆栈。
- `python -B web/browser_test.py SITE RESULTS ENGINE --codec CODEC`，本机 Chrome 另加 `--chrome`。[Chrome 复跑](evidence/regression-chromium-02.txt)、[Firefox](evidence/regression-firefox-01.txt)、[WebKit](evidence/regression-webkit-01.txt) 在桌面与移动尺寸下完成常规检查，含正常首次仅请求一次 WASM、缓存缺失和停服重载。保留浏览器原有警告。
- `python -B qa/web-polish-105/upgrade.py ORIGINAL_WEB SITE NEW_DIR --engine ENGINE` 从 #116 的 Web 导出切至完整候选版。[Chrome](evidence/upgrade-chromium-01.txt)、[Firefox](evidence/upgrade-firefox-01.txt)、[WebKit](evidence/upgrade-webkit-01.txt) 的旧标签在新版等待时保留合成输入。主动关闭后新标签加载新缓存。停服后刷新成功，全新上下文首次访问出现预期连接失败。恢复服务、清除测试缓存后显示仅在线。ENGINE 依次为 chromium、firefox、webkit。
- [原始日志摘要和文件时间](evidence/origin.json)用于识别本机记录。提交文本以 LF 保存，移除本地路径前缀和行末空白。文件写入时间不等于命令耗时。

## 检出时的换行差异

首次用本机默认 Git 选项导出暂存树，app.js 摘要断言失败。独立比较发现 `core.autocrlf=true` 时导出含 447 个 CRLF，转换回 LF 后与 Git 保存的原始字节完全一致。[附加复核](evidence/lineendings-check.txt)在加入此记录前的暂存树上完成。复核可在该分支用 `git -c core.autocrlf=false archive --format=tar --output=CHECK.tar HEAD web/static/app.js` 生成独立文件，提取后用 SHA-256 对照执行清单的 candidate_app_sha256。请在新的检出目录保留 LF，不要改用户全局设置。当前 web/build.py 按实际字节生成版本，不能把不同换行配置下的结果宣称为同一份可重现构建。

## 给下一位审查者

请复核首次安装提前失败和 controllerchange 的先后顺序，特别是正常首启仍只请求一次 WASM 的约束。后续可在受限网络上独立测量安装中断时实际传输的字节，评估是否需要减少重复请求。实际磁盘耗尽、系统自动驱逐缓存、移动设备和公网环境仍未验证。没有清理用户缓存或变更发布策略。
