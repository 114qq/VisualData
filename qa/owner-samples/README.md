# #105 · 本地样例与字节核对

给所有者的独立验收辅助工具，使用合成数据。没有改动产品、现有预览包或 M001。生成目录中的 **index.html** 可单独离线打开。选择样例，下载 PNG 原图，交给实际的 VDCode 读取，再将恢复文件拖回页面。核对使用原始字节，允许文件改名。等长错误会报告首个不同字节的位置，从 1 开始。切换样例、取消和迟到的读取都不能保留旧成功状态。

## 生成与复查

只使用已验证的原始预览，先核对整包的 GitHub 摘要与 SHA256SUMS，再运行程序。准备步骤会运行 Windows 原生程序。内置的版本和入口哈希检查不能替代对整个依赖目录的审核。[固定输入和摘要](https://github.com/114qq/VisualData/blob/fd99628d04f201aead0ac0c4627ef9cdd2fd7ad1/reviews/105-windows-preview/inputs.json)列出 #106、#111 的原始下载。不要用其他提交替换它们。旧下载有时限。

在本目录运行以下命令。参数指向两个已解压的所有者目录和一个不存在的新目录。生成仅需 Python 3.10+ 和这两份经过核对的 Windows 预览。浏览器验证另需现有的 Playwright Python、Chrome 及匹配的 Firefox 和 WebKit。

```text
python -B prepare.py OWNER_106 OWNER_111 NEW_SAMPLES
python -B check.py NEW_SAMPLES chromium firefox webkit
```

两个 Windows 程序分别生成并交给对方解码，逐字节对照 14 字节教程文本、中日英文、BOM 与混合换行、含零二进制、空文件、单个零字节及 3313 字节上限。候选生成的 7 张图、7 份原件、3314 字节和截断 PNG 两份负例、核对页、SHA256SUMS 一共 18 个文件。拒绝用例同时检查返回状态和输出不存在。核对页只比较样例，不证明解码器、文件来源或保密性。输入过大时在读取前拒绝。仅用无敏感内容的样例进行人工验收。

## 执行与失败记录

- [生成](evidence/kit-repeat.txt)和[输出摘要](evidence/sample-checksums.txt)。初次默认运行在截断图的原始 stderr 解析处失败，促成 [#115](https://github.com/114qq/VisualData/pull/115)。生成器为旧版两个子进程显式设置 OPENCV_LOG_LEVEL=SILENT，仍对完整回复做严格解析。以父进程 INFO 重跑后所有输出摘要相同。
- 初版相邻文件链接在 Chrome 与 WebKit 下载超时。改为嵌入后发现测试错误假设所有图宽 720，实际最大样例为 2000×2500。改读 PNG 头并验证图片字节。WebKit 直接设置输入也有一次超时，最终流程通过可见按钮触发浏览器选择器。见[失败摘录](evidence/failures.txt)。
- 离线 [Chrome](evidence/kit-chromium.txt)、[Firefox](evidence/kit-firefox.txt)、[WebKit](evidence/kit-webkit.txt) 各验证 16 个下载、7 组内容、等长错误、超限、模拟拖放、取消和迟到回调。移动尺寸是窄视口。未点击真实操作系统对话框。
- 在本机 Chrome 先加载固定预览，再进入离线模式。使用 [#115 同版测试驱动](https://github.com/114qq/VisualData/blob/0f5c24ff0f3b246f5328030d14bc11475573c5f7/web/browser_test.py) 的 read_input、generate 和 reference_read，逐项将这 7 张图片送入 [#111 Web](evidence/kit-across.txt) 与 [#115 Web](evidence/kit-across115.txt)。分别在浏览器导出恢复文件，再逆向由网页生成 PNG，由 #115 的已打包 Windows codec 解码。相关往返期间未观察到网络请求。
- 以上仅为本地软件核验。交接给另一审查者按[清单](evidence/manifest.json)重查。所有者仍需实际完成 Windows 对话框、显示缩放和双向另存操作。样例页未包含在合并候选内，无需等待本工具来构建原预览。
