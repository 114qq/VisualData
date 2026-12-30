# #118 · Windows 上的 Web 进程内存

**结论**　[统一预览](https://github.com/114qq/VisualData/actions/runs/52667879194/artifacts/18205474466) 的原 QA 报告在 after_offline 写入桌面 974,168,064 字节，移动模拟 924,241,920 字节。[原计算](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/browser_test.py#L89)逐个相加 Playwright 及其子进程的 RSS，共享页会重复计入。这里单列浏览器、渲染、GPU、工具、驱动和其他进程。没有测到“网站有 1 GB”的结论。

[完整表](RESULTS.md) · [最终 6 次原始记录](evidence/batch-2) · [首批与失败现场](evidence/batch-1) · [控制测试](evidence/controls.txt) · [证据清单](manifest.json)

桌面三轮中位数从空白页 USS 161.5 MiB 增至加载后 449.4 MiB，同轮差值中位数 287.9 MiB。加载阶段渲染进程组由 37.1 增到 220.5 MiB，浏览器主进程由 29.7 增到 109.2 MiB。离线最大样例后进程树 USS 为 550.6 MiB，模拟窄屏为 504.4 MiB。后者三次范围 499.4–610.5 MiB。组中位数不能直接相加。进程树增量包含浏览器基础设施、绘制、缓存及测量开销，尚无法分解为应用对象或 GPU 显存。

## 测量边界

- Windows 10 19045 x64，Chrome 159.0.8154.113 headless，Playwright 1.66.1，psutil 7.2.2。每轮重建驱动、浏览器进程和临时配置，桌面与窄屏交替，系统磁盘缓存未清空。只使用本机回环。固定来源与包哈希见清单。校验 Web 清单及全部 19 个成员，并在可信的固定源码树下使用原浏览器驱动。未修改导出物。
- 每阶段等待 750 ms 后依次读取本 Python 进程的后代，未包含 Python 或其他已打开的 Chrome。PID 和角色按进程快照记录。只保留进程类型，未保存命令行、路径或用户标识。RSS 为驻留工作集，private 为 Windows [私有提交字节](https://learn.microsoft.com/en-us/windows/win32/api/psapi/ns-psapi-process_memory_counters_ex)，USS 为 psutil 报告的独占驻留字节。私有提交并非物理驻留，Windows 此接口未提供 PSS。快照不同步且不代表峰值。
- [测试钩子](memory.js)仅在新页面初始化时观察实例导出的 Memory，以弱引用读取当前 [buffer.byteLength](https://developer.mozilla.org/en-US/docs/WebAssembly/Reference/JavaScript_interface/Memory/buffer)。这是该文档的逻辑线性内存长度。它不测堆内有效使用量、进程实际驻留或后台 Worker 内存。不要再加到进程列。弱引用和测试本身仍有开销。
- 顺序为 about:blank、加载并受离线 Worker 控制、44 字节文字创建后读回、断网重载、离线 3,313 字节创建后读回。每次下载逐字节对照，核对摘要，操作期间无 HTTP 请求。与原 CI 的截图、负例及选择器序列不同，因此不能按绝对值直接做回归判断。
- 首批五次通过，第三次移动模拟在读取最大样例时等待保存按钮超时，保留全部快照与[报错摘录](evidence/batch-1/execution.txt)。相邻记录落盘时间相差约 51 分钟，原因未明，不能由此判断是内存不足或产品缺陷。未修改脚本和 65 秒超时，整批重跑一次并报告这批所有 6 轮，未挑选单次结果。首批状态为 failed 的样本不能进入汇总。

## 复做

使用原 #116 浏览器测试环境及匹配的本地 Chrome。仅在核验过的 #116 源码与 ZIP 解压目录上执行。从当前目录运行以下命令，输出目录必须不存在。

```text
python -B measure.py OWNER/Web SOURCE_116 NEW_RESULTS
python -B report.py NEW_RESULTS
python -B test_report.py -v
```

请独立复核进程角色、样本数量、原始 PID 和聚合方式。建议后续在受控电源状态重复长时间离线载入，记录进程退出与渲染分配，另由实际 Android 和 iOS 设备验证。此项不阻塞试用，无优化、泄漏判断或设备最低配置声明。
