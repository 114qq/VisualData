# #105 · 离线样例与恢复文件核对

**[单文件核对页](evidence/combined/owner-check.html)** 可从 GitHub 下载原始 HTML 到本机后离线打开。页面内嵌 7 组公开合成样例和 4 个错误样例。无需安装 Python 或下载旧预览即可使用。页面 SHA-256 为 `ce3d5b7c42db978fc7f910d70086ea773355444c6605a31830e01ad8728046b3`。

1. 从核对页选择样例，下载 PNG 原图。用 [#116 统一预览](https://github.com/114qq/VisualData/pull/116) 的 Windows 或 Web 端读取，另存到新文件。
2. 把恢复出的文件拖回核对页，或用按钮选择。可以改名。核对页显示原件和恢复文件的 SHA-256。长度相同时还会逐字节比对，只有两项都一致才显示通过。等长错误显示首个不同字节的位置，从 1 开始。长度不符立即拒绝，不读取超长内容。
3. 反过来可以下载原文件，让两端分别创建再互读。最后尝试 3,314 字节超限输入、截断 PNG、定位图案损坏和配置不受支持的卡片。应拒绝错误输入，不能保存上一次的旧结果。
4. 页面使用浏览器的 [SubtleCrypto.digest](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/digest) 计算原始字节的摘要。切换样例、取消或迟到的异步读取和摘要计算不会沿用先前的成功状态。无法计算摘要时保留未通过状态。页面没有上传功能。比较成功只能说明文件与公开样例相同，无法验证来源、保密性或实物扫描效果。请使用非敏感测试数据。

## #114 和 #116 的实际复核

| 测试输入 | 提交与运行 | 整包 SHA-256 |
| --- | --- | --- |
| #114，仅用于追溯旧验收要求 | [e5cb6f9](https://github.com/114qq/VisualData/commit/e5cb6f949c5e613d8a5f726d449870b12d1900fe) · [52659739306](https://github.com/114qq/VisualData/actions/runs/52659739306/artifacts/18203796030) | `5eafcbe37e1bf6d297182384e734ea1e15dc4b5758371d23d9d0ab928e183d05` |
| #116，所有者试用 | [33f3fb9](https://github.com/114qq/VisualData/commit/33f3fb9a4d0101f2967e216c4135500b46ddba51) · [52667879194](https://github.com/114qq/VisualData/actions/runs/52667879194/artifacts/18205474466) | `319c86f7696de0c695c8e9de9f388e8793f0b0b135a76b5c2f608b785addae6d` |

- Windows 10 19045，Python 3.10.11，Playwright 1.66.1。[生成记录](evidence/combined/windows.txt)覆盖两个固定 Windows codec 双向互读。两个 Windows 目录的 1,325 和 1,324 个文件在执行前分别核对。保留[旧版 #106 与 #111 重跑](evidence/combined/windows-prior.txt)，两组得到相同的[19 项输出清单](evidence/combined/sample-checksums.txt)。含清单共 20 个文件。3,313 字节样例通过，3,314 字节和三个错误图像均拒绝，未写出恢复结果。
- [#114 实际 Web 与本版 Windows](evidence/combined/owner-114.txt)、[#116 实际 Web 与本版 Windows](evidence/combined/owner-116.txt)均由本机 Chrome 首次通过回环地址加载，再离线重载。浏览器读入套件图片并导出原始字节，然后网页另行生成 PNG，由对应 Windows 程序恢复。每次错误图片之前重新读取正确样例，确认随后隐藏旧内容、清除摘要、禁用保存。每版 7 组互读、4 项拒绝，操作期间均无 HTTP 请求和页面错误。
- [Chrome](evidence/combined/chromium.txt)、[Firefox](evidence/combined/firefox.txt)、[WebKit](evidence/combined/webkit.txt) 均在空目录只打开单个 HTML，离线核对全部 18 个下载和两个摘要。覆盖篡改期望摘要、等长差异、长度异常、拖放、取消和两类迟到结果。另有[三项生成器保护测试](evidence/combined/guards.txt)。移动尺寸为窄视口，拖放和取消由程序触发。
- 两个新增 PNG 从 [#114 的 invalid_inputs](https://github.com/114qq/VisualData/blob/e5cb6f949c5e613d8a5f726d449870b12d1900fe/web/browser_test.py) 产生。profile.png 对应 unsupported.png，damage.png 对应 damaged.png。分别为三份头部指向未支持配置的栅格和定位图案受损的栅格，PNG 本身可解码。[旧版与统一版原始拒绝记录](evidence/combined/fixtures.txt)均为通用无有效网格原因，未要求程序识别具体错误子类。

## 复做与交接

核对 GitHub 摘要、整包索引和来源后再执行代码。采用两个独立的解压目录，保留 Windows 目录的原始文件集。校验命令需 Python 3.10+ 及已有的浏览器依赖。输出目录必须不存在。实际生成操作会调用本机 Windows 可执行程序。只想试用核对页可跳过全部命令。

```text
python -B test_prepare.py -v
python -B prepare.py OWNER_114 OWNER_116 NEW_SAMPLES
python -B check.py NEW_SAMPLES chromium firefox webkit
```

对两版分别切换到对应提交的源仓库根目录，运行 `python -B PATH_TO_HELPER/verify_owner.py NEW_SAMPLES OWNER`。按原仓库设置检出 LF，保留实际 web/browser_test.py 和其依赖。临时回环服务只提供导出后的 Web 目录。历史复做可用 `python -B prepare.py OWNER_106 OWNER_111 OTHER_NEW_SAMPLES`，见[历史下载摘要](https://github.com/114qq/VisualData/blob/338d0590ee00adf8d33f5962a4e0e6e79d78e6f4/reviews/105-windows-preview/inputs.json)。短期归档过期后不可把其他构建记作原始样本。

首版和失败记录保留在 [d538d09](https://github.com/114qq/VisualData/tree/d538d09360886dba55f9bde37e9a7cb44ec391df/qa/owner-samples) 和 [failures.txt](evidence/failures.txt)。其两项拒绝样例、16 项下载和仅显示原件摘要的核对页均为历史数据。早期原生诊断污染促成 [#115](https://github.com/114qq/VisualData/pull/115)。本次对 #106、#111、#114 的子进程保留静默诊断兼容处理，#116 直接继承父环境，验证其内置修复。原包均未更改。

请独立审查者按 [manifest.json](evidence/manifest.json) 核对结果和来源。手动的原生文件选择器、缩放和真实手机验收仍待完成。此工具独立提交，未进入产品或任何预览包，未修改 M001 格式。
