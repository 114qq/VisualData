# VDCode 0.1 · #116 试用指南

只用 [#116 整包](https://github.com/114qq/VisualData/actions/runs/52667879194/artifacts/18205474466)（318,342,138 字节，预计 2027-01-13 03:17:03 UTC 到期）。可能需要登录 GitHub。解压后的 SOURCES.json 应为 [33f3fb9a4d0101f2967e216c4135500b46ddba51](https://github.com/114qq/VisualData/commit/33f3fb9a4d0101f2967e216c4135500b46ddba51)。试用内容为明文，只用公开样例，不提供个人文件、凭据、剪贴板内容或带隐私的截图。

### 1 · 校验和解压

在 ZIP 所在的本地文件夹打开 PowerShell，把第一行改为实际文件名。出错或摘要不符时停止，勿运行该文件。

```powershell
$zip = '.\owner.zip'
$expected = '319c86f7696de0c695c8e9de9f388e8793f0b0b135a76b5c2f608b785addae6d'
if ((Get-Item -LiteralPath $zip -ErrorAction Stop).Length -ne 318342138 -or
    (Get-FileHash -LiteralPath $zip -Algorithm SHA256 -ErrorAction Stop).Hash -ne $expected) {
    throw 'Wrong #116 ZIP'
}
'Verified #116 ZIP'
```

看到 Verified 后，用资源管理器「全部解压」到一个**不存在的新目录**，例如 D:\VD116-A。也可先审阅同目录的 [Verify-Owner.ps1](Verify-Owner.ps1)，在策略允许时运行 `.\Verify-Owner.ps1 -Zip $zip -ExtractTo D:\VD116-A`，它还核对 1,383 个文件。两种解压方式选一种。不要覆盖旧文件或使用中断的解压目录。请勿单独移动 EXE。

### 2 · 启动并互读

打开 `Windows\VDCodePrompt.exe` 和 `Start-Web.cmd`。后者需要本机 Python 3.10+。保持服务窗口开启，以打印的本机地址为准。可先用 `Guide\assets\hello.txt`，再用 [#117 独立核对页](https://github.com/114qq/VisualData/blob/02aa18c3543537691b8f632c907a2bb7ce8702c3/qa/owner-samples/evidence/combined/owner-check.html) 的原文件及反例。下载原始 HTML 后离线打开。用 PNG 原图，另存到新文件，保留原件。核对页只比较内容。也可用 `Get-FileHash -Algorithm SHA256 -LiteralPath .\hello.txt, .\recovered.bin` 对比两份文件，按实际路径替换。

相同版本默认会复用端口。要测独立关闭，从同一已验证 ZIP 另解压一份到新目录 B。分别在 A、B 根目录各开一个 PowerShell 窗口，执行下行，各自打开打印的地址。端口 0 表示让系统选空闲端口。用 Ctrl+C 停止指定窗口中的服务。

```powershell
python -B -c "import preview; preview.launch(preview.ROOT / 'Web', 0, False)"
```

### 3 · 手工验收记录

按包内 [ACCEPTANCE.md](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/ci/preview/ACCEPTANCE.md) 操作。日期 ____　Windows 版本和内部版本号（winver）____　浏览器及版本 ____　显示器分辨率与缩放 ____　端口 A/B ____。每行填通过、失败或待测，附实际现象。失败请记复现步骤、预期和实际结果即可。

| 操作 | 手工结果 |
| --- | --- |
| Windows 与 Web 各切换中文、英文、日文 | 待测 |
| 两个端口各验证可用。停 A 后 B 仍可读取，再重开 A，停 B 后 A 仍可用 | 待测 |
| Windows 创建 hello.txt → 保存 PNG → Web 读取另存，恢复 14 字节且 SHA-256 相同 | 待测 |
| Web 创建含零字节样例 → 保存 PNG → Windows 读取另存，字节和摘要一致 | 待测 |
| 空文件与 3313 字节双向创建、读取和另存，逐字节相同 | 待测 |
| 3314 字节两端均拒绝，旧图片不可保存 | 待测 |
| 已成功后再读取截断、定位损坏、不支持的图片，提示错误且不能保存旧结果 | 待测 |
| Windows 原生选择器在创建和读取时各取消再重选，结果与按钮状态正确 | 待测 |
| 浏览器系统选择器在创建和读取时各取消再重选，结果与按钮状态正确 | 待测 |
| 100% 缩放，检查文字、按钮、预览、保存和文件对话框 | 待测 |
| 125% 缩放，重复上项 | 待测 |
| 150% 缩放，重复上项并恢复原设置 | 待测 |
| Web 首次加载后断网刷新，创建、读取、下载和网络记录符合预期 | 待测 |
| Guide 中英文、样例、限制说明及临时下载有效期 | 待测 |
| iOS / Android 分别记录真机选择、原图保存、重开与恢复。无受信环境就留待测 | 待测 / 待测 |

仅本机回环地址可用。请勿将本机服务暴露到局域网。微信相关工作按所有者要求暂停。自动化记录见[交接](HANDOFF.md)，不会代填本表。
