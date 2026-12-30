# #105 · 普通用户免装 Python 的 Web 启动路径

[任务](https://github.com/114qq/VisualData/issues/105#issuecomment-8217041933) · [实测传输](README.md) · 方案评估，等待所有者选择。没有新增启动器、依赖、域名或部署。

**建议**　把日常在线试用和首次完全离线试用分开。若后续批准托管，日常试用优先选择专用 HTTPS 站点，用户只需打开网址。离线首次使用仍保留现有 Windows 桌面端。只有明确需要在没有 Python 和网络的机器上首次打开 Web 界面时，再评估专用回环启动器。

| 方法 | 已知增量与启动 | 离线与更新 | 暴露面及待审证据 |
|---|---|---|---|
| 现有 Start-Web.cmd | 需系统 Python 3.10+。无需随包解释器。四次独立端口从启动进程到 HTTP 清单和 PCK 可读为 1,562–1,766 ms | 本地文件可从冷态离线启动。重新下载完整匹配版本 | 系统 Python、默认浏览器、回环端口冲突和版本识别。继续审查运行环境及现有分发材料 |
| 专用 HTTPS 静态预览 | 无本机启动器。首次加载有网络要求。仅在回环 Chrome 测得 gzip 9.35 MiB、Brotli 7.63 MiB 响应正文，公网启动时间未知 | 初次成功缓存后可离线刷新，清理或驱逐存储会失效。版本切换先准备新资源并验证，再切换 worker，可回退 | 单独来源，固定静态资源清单，限制请求与日志，禁止上传用户文件，检查托管商记录、脚本来源、隐私、第三方声明和更新责任 |
| 专用 Windows 回环启动器 | 仅提供静态响应。依赖和最终签名包大小、冷启动时间尚未测量 | 首次可从本地离线，启动器与匹配资源整体更新 | 需维护请求解析、浏览器打开、关闭、端口回退、签名、运行时和第三方声明。优先使用已有维护者的服务器库 |
| 随包私有 CPython | 历史 3.11.9 AMD64 嵌入包 ZIP 11,249,023 字节，仅为参考样本，尚无集成包大小或时间 | 随本地归档更新，首次可离线。需独立维护补丁、隔离导入路径并测试兼容性 | 必须单独核查解释器、标准库、OpenSSL 等确切成分、链接和许可。现有冻结编码器不提供通用解释器入口 |

## 证据与试验条件

- [本机对照日志](https://github.com/114qq/VisualData/blob/1e7a091382797e8e4b34b7d6e25aaa0c6589070a/qa/owner-116/logs/controls.txt) 的计时包含清单和 PCK 检查。未测完整页面可交互时间。原始 Web [导出要求](https://docs.godotengine.org/en/stable/tutorials/export/exporting_for_web.html) 与 [service worker 条件](https://developer.mozilla.org/en-US/docs/Web/API/Service_Worker_API/Using_Service_Workers) 需要正常的来源与响应类型。直接双击 HTML 无法作为离线验收依据。[浏览器存储驱逐机制](https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria) 使首次缓存成功不能保证永远可用。
- [Python 嵌入分发说明](https://docs.python.org/3/using/windows.html#the-embeddable-package) 仅说明集成路径。历史参考包 python-3.11.9-embed-amd64.zip SHA-256 为 `009d6bf7e3b2ddca3d784fa09f90fe54336d5b60f0e0f305c37f400bf83cfd3b`。没有选定该版本。对外托管须独立评审，[Python 标准库 HTTP 服务的适用限制](https://docs.python.org/3/library/http.server.html) 不能因本地验证通过而忽略。
- 如批准本地启动器原型，仅绑定 127.0.0.1，启动前检验资源清单与签名。只读固定路径，拒绝目录列举、链接跳转、跨来源写入和错误主机。保留 MIME、编码回退和版本隔离。验证占用端口、两实例独立关闭、端口复用及浏览器未启动等情况。禁止暴露桌面编码器、用户路径或任意文件接口。
- 候选对照应记录新增 ZIP 和磁盘字节、进程到首响应、页面可交互时间、首次与再次离线、清缓存、版本升级回退和三引擎双向读回。至少分开记录无 Python 的干净系统和已安装 Python 的系统。托管方案还需单独批准外网测试、隐私和分发审查。
