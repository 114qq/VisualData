VDCode 0.1 试用版 · Windows 与网页互读

请先把整个压缩包解压到本地新目录。只使用非敏感测试文件，保留原件。

1. 双击 Windows\VDCodePrompt.exe。请选择“生成”，输入 Hello, VDCode!
   或选择“导入任意文件”导入 Guide\assets\hello.txt，生成并保存 PNG。请勿单独移动 EXE。
2. 双击 Start-Web.cmd，将运行本机 Python 3.10 或以上版本。
   浏览器会自动打开本机预览。默认地址为 http://127.0.0.1:8105/ 。
   若端口已被其他版本或程序占用，会自动换用空闲端口，以窗口显示的地址为准。
   请选择“读取”，打开刚保存的 PNG。
   也可先试 Guide\assets\hello.png。关闭服务窗口可停止本机预览。
   Web 的 WASM 不能直接双击 HTML 运行。网页只在本机处理文件。
3. 下载恢复的字节。recovered.bin 是原始内容，文件名和类型需要自己保留。
   再从网页生成 PNG，交给 Windows 读取。请按原文件传输，不要截屏或压缩。
4. 双击 Guide\index.html 查看中文教程，Guide\en\index.html 为英文版。
   已经解压本包就无需从教程再次下载。单独的构建下载有时限并可能要求登录。

样例正文为 14 字节，不含换行。用 PowerShell 的 Get-FileHash 核对原件和恢复文件。
SHA-256  aa2b19a2ccf016d811858883bf508aa41232ae0ed447bceb6c2415e29b6360e6
单张上限 3313 字节，按 UTF-8 字节数计算。当前格式没有加密功能。

ACCEPTANCE.md 是人工验收清单。SOURCES.json 记录提交、构建时间和下载来源。
SHA256SUMS 覆盖包内其他文件，QA 目录保存软件测试记录。
Windows 和 Web 各自包含 INVENTORY.json、DISTRIBUTION.txt 和许可文本。
本包仅供所有者试用。正式分发仍需核实依赖许可与导出模板，并完成人工验收。
