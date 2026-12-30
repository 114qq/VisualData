# VDCode 0.1 所有者验收单 · #105

记录 SOURCES.json 的 source、系统、浏览器版本、日期和每项结果。保留原文件，选用无敏感内容的测试数据。

- [ ] 解压到新目录，启动 Windows\VDCodePrompt.exe 和 Start-Web.cmd。两端均能切换中文、英文和日文。
- [ ] 如需同时试用两份不同的预览，保留第一个窗口，再从第二个目录启动 Start-Web.cmd。核对窗口显示不同的本机地址，两个页面各自可用。分别关闭窗口，确认另一版仍可用。
- [ ] 在 Windows 创建并保存 Guide\assets\hello.txt 的 PNG 原图，在网页打开，保存恢复文件。对照 README.txt 的 14 字节与 SHA-256。
- [ ] 反向操作。用 Web 导入含零字节的文件并保存 PNG，Windows 读取并另存。用 PowerShell 的 Get-FileHash 分别检查两个文件的完整 SHA-256。
- [ ] 创建、读取和保存空文件及 3313 字节文件，两个方向均逐字节一致。3314 字节应明确拒绝。
- [ ] 打开损坏图片、普通照片或不支持的卡片。检查错误提示，确认无法保存上一次的旧结果。
- [ ] 在两端用系统文件选择器取消创建与读取，再重选新文件。检查错误、回退、旧结果和保存按钮状态。
- [ ] Web 完成首次加载，断网后刷新、创建和读取。核对浏览器网络记录与下载文件。
- [ ] 在 Guide 中切换中英文，查看样例、限制和临时下载到期提示。
- [ ] 如有真机，在受信任的测试环境分别核对 iOS 和 Android 的选择、下载、转存原图及恢复。另记微信内实际结果。未运行就留空。

可在空测试目录中生成边界文件并核对恢复内容。请将最后一行替换为对应的实际文件名。

~~~powershell
foreach ($size in 0,3313,3314) {
  [IO.File]::WriteAllBytes((Join-Path $PWD "vd-test-$size.bin"), [byte[]]::new($size))
}
Get-FileHash -Algorithm SHA256 -LiteralPath .\vd-test-3313.bin, .\recovered.bin
~~~

失败时记录复现步骤、期望、实际结果和不含私人数据的截图。自动化只派发了浏览器取消事件，仍需人工操作系统对话框。保留 Preview 状态，许可核查和所有者确认均未完成。
