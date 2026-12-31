# VisualData Web preview · #96

## 试用

下载对应提交的 **VisualData-Web** 构建，解压到新目录。请从本机回环地址或受信任的 HTTPS 静态站点打开。直接双击 HTML 文件无法启用离线缓存。无需登录。

1. 在“生成”中输入文字，或点“导入文件”以保留原始字节。接受空文件到 3313 字节。卡片内容为明文，请勿放入秘密信息。
2. 点“生成卡片”，等到验证通过，下载 PNG。请作为文件附件发送原图。
3. 在“读取”中点“打开 PNG”，选择下载的图片。核对字节数和 SHA-256，下载恢复文件。原文件名不包含在卡片中，保存时请自行补回扩展名。文件重命名和覆盖提示由浏览器控制。
4. 首次访问需要联网。等到显示“离线缓存条目齐全”，再关闭本地服务器或断网，刷新同一地址，重复以上步骤。这个标记只检查当前版本应有的资源 URL 是否在缓存中，未检查响应状态、MIME 或内容完整性。缺少条目时仅能在线使用。
5. 使用窗口右上角的语言菜单切换中文、英文和日文。文件内容由本机处理。原始 PNG 是支持的传输方式，截图、剪裁或缩放可能导致恢复失败。

| 场景 | 此时能确认什么 |
| --- | --- |
| 新浏览器首次打开 | 需要联网才能取得程序和安装缓存 |
| 已有控制页面的后台脚本，缓存条目齐全 | 可以尝试离线刷新，仍需内容有效且浏览器支持 |
| 缓存条目缺失、已被清理或无法检查 | 再次打开需要联网，当前已加载的页面可能仍能工作 |
| 页面打开成功 | 只说明这次启动成功，无法单独证明下次能离线打开 |

页面在启动、控制页面的服务工作线程更换、联网、断网和标签页重新可见时检查缓存。清除站点数据或浏览器静默回收空间可能使缓存失效。页面无法立即发现所有变动，也不会自动修复。请先保存尚未导出的数据。

## Build and serve

Use the same Git checkout as the artifact. From the repository root, with the Godot 4.6.3 console executable and matching Web release template installed, build into a fresh directory. The development server binds to loopback and serves static files with gzip. Use Python 3.10 or later.

```sh
python web/build.py --godot godot --output site
python web/serve.py site --port 8096
```

For a downloaded artifact, skip the build and point the server at the extracted folder containing index.html. Open [the local preview](http://127.0.0.1:8096/). Use a fresh browser profile or port when comparing two revisions. An older open tab can keep a previous worker active. Browser storage eviction can remove the offline cache.

The Web-only scene inherits the #93 redesign and uses its inspector, palette and verified preview guard. Browser controls handle mobile typing, selection and downloads. The #51 native codec and fractional sampler run in Godot. The adapter uses #45 request identities with a real file chooser. Empty binary files are accepted separately from empty images. Downloads are offered only for verified results. The app has no file server, upload endpoint or telemetry. The worker caches a closed list of application URLs. Only the language preference is saved by the page.

## Regression checks

Install requirements-decoder.txt and web/requirements-test.txt in an isolated Python environment. The CI workflow runs all three engines on the same artifact. On Linux use Xvfb and the workflow's software rendering flags for the headed Firefox and WebKit checks.

```sh
python -m playwright install chromium firefox webkit
python -B web/check.py godot site-qa
python -B web/browser_test.py site-qa results chromium
python -B web/browser_test.py site-qa results firefox
python -B web/browser_test.py site-qa results webkit
```

Pass `--codec <verified-Windows-P0-codec.exe>` to test the actual Windows package instead of the Python reference. Use a new results folder per repeat. The tests open real chooser and download events, stop the loopback server, reload, and compare downloaded bytes. The 390×844 touch viewport is desktop emulation. Memory samples include the Playwright driver and its browser subprocesses and may count shared pages twice. No phone hardware, cross-device transfer, installation or public hosting is certified by these runs.

## File chooser regressions

The browser suite now checks both creation and reading after a verified result. It delivers a browser `cancel` event to a real chooser input, checks stale downloads and digest fields, and tries the next operation. It also holds one selected file's real `arrayBuffer()` result until a later tab switch or replacement import is complete. The tests wait for the suspended input to be removed, then verify visible state, downloaded PNG and independent byte recovery. No application callback is replaced. This covers the page lifecycle only. OS dialog interaction and real phone behavior still require device checks.

See [#96 picker observations](evidence/picker/HANDOFF.md).
