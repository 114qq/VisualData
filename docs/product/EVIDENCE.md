# #105 · 证据与交接

[主要结论](PRODUCT-READINESS-AUDIT.md) · [标注页](REVIEW.html) · [13 张原图的 SHA-256 与尺寸](evidence/screens.json) · [本轮清单](manifest.json)

## 桌面

[英文首次打开](screens/desktop-create-en.png) · [中文创建](screens/desktop-create-zh.png) · [读取](screens/desktop-read-zh.png) · [高级检查](screens/desktop-inspect-zh.png)

原包使用 [#116](https://github.com/114qq/VisualData/pull/116) 提交 33f3fb9a4d0101f2967e216c4135500b46ddba51，运行 [52667879194](https://github.com/114qq/VisualData/actions/runs/52667879194)，归档 18205474466，SHA-256 为 `319c86f7696de0c695c8e9de9f388e8793f0b0b135a76b5c2f608b785addae6d`。本轮核对解压清单，Windows/VDCodePrompt.pck 为 `0cdaf0da2b78eea603dd5eb0b385194527485c8dc694ab762e3ceed7226370c1`。

[Godot 4.6.3 官方引擎日志](evidence/engine.txt)。用 --main-pack 直接加载原 PCK，--script 指向外部临时驱动，使用 --resolution 1000x720 --rendering-method gl_compatibility。驱动只切换场景已有的语言、页面和检查模式，按 [Godot Viewport](https://docs.godotengine.org/en/stable/classes/class_viewport.html) 的帧绘制信号取图。真实渲染内容不含系统窗口装饰。没有截取桌面、录制个人资料或把自动场景操作当作真实用户验收。复现时把 AUDIT_SCREEN_DIR 指向新建空目录，临时驱动如下。

~~~gdscript
extends SceneTree

var app
var folder := OS.get_environment("AUDIT_SCREEN_DIR")
func _initialize() -> void:
	call_deferred("_capture")

func _snap(label: String) -> void:
	for index in 5:
		await process_frame
	await RenderingServer.frame_post_draw
	var shot := root.get_texture().get_image()
	var error := shot.save_png(folder.path_join(label + ".png"))
	print("SHOT ", label, " ", shot.get_size(), " status ", error, " ", app.current_page, " ", app.visual_style, " ", TranslationServer.get_locale())
	if error != OK:
		quit(8)

func _capture() -> void:
	var scene = load("res://scenes/main_redesign.tscn")
	if scene == null:
		quit(2)
		return
	app = scene.instantiate()
	app.interface_languages.preferences_path = folder.path_join("test-language.cfg")
	root.add_child(app)
	await _snap("create-en")
	for idx in app.language_selector.item_count:
		if app.language_selector.get_item_metadata(idx) == "zh_CN":
			app.language_selector.select(idx)
			app.language_selector.item_selected.emit(idx)
			break
	await _snap("create-zh")
	app._set_page("decode")
	await _snap("read-zh")
	app._toggle_visual_style()
	await _snap("inspect-zh")
	quit(0)
~~~

## Web

[启动瞬间](screens/web-early.png) · [首次就绪](screens/web-initial.png) · [创建成功](screens/web-create.png) · [读取成功](screens/web-read.png) · [缓存缺失误报](screens/web-missing-cache.png)

- 使用相同 #116 Web 字节。首次就绪、创建和读取取自 [#121 完整包检查](https://github.com/114qq/VisualData/tree/c3ea744eb6f99616c213ed7125eb90f8b8cb2062/qa/size-116/evidence/owner/results)。[原始驱动](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/browser_test.py) 使用固定多语和二进制样例。
- [冷启动探针](evidence/first-load.txt) 通过独立 Chrome 上下文在请求 index.js 时延迟 1,700 ms，正文保持原样。页面出现后、应用就绪前取图。此人为延迟只用于暴露初态，不计入性能值。普通回环运行从“正在启动”到“可离线使用”过快，首次尝试跨过状态变化，未用于启动截图。
- [缓存与布局探针](evidence/probe-01.txt) 在新的临时 Chrome 上下文访问 127.0.0.1，核对 INVENTORY.json 为 `0dc8c0c29477972da77dd03303c0be5715647a0f769d18aa760bab090cb5367b`。依次切换中、日、英三语及 320/390/820/821/1220 CSS 像素宽度。记录文档宽度、页脚/输入/动作上边缘、选择器标签和计算颜色。宽度变化没有覆盖真实键盘和读屏器。
- 缓存复现仅限新建的临时测试配置。在应用 ready 后确认该 scope 下有 14 项且包含 WASM。删除这个测试配置下对应的 Cache Storage 缓存，保留注册和控制器。联网刷新等待 ready，对照离线标签及 caches.match 的 HTML 与 WASM。随后只把测试上下文设为 offline 再刷新。脚本捕获导航异常，探针退出 0，**产品在最后一步失败**。请独立回归，不要删除用户浏览器数据。

## 介绍站与帮助

[中文桌面](screens/site-zh-CN-1360.png) · [中文窄屏](screens/site-zh-CN-390.png) · [英文桌面](screens/site-en-1360.png) · [英文窄屏](screens/site-en-390.png)

使用 [#102 固定源码](https://github.com/114qq/VisualData/tree/c8a3604ddac28fe4b32bb7d7508370fab58277f1/launch) 的 launch/build.py 和 launch/check.py，参数为独立新输出目录与 chromium --chrome。[构建 14 页](evidence/site-build.txt)，[核对 42 个布局和 228 个引用](evidence/site-check.txt)。未验证公网下载。[#119](https://github.com/114qq/VisualData/blob/1e7a091382797e8e4b34b7d6e25aaa0c6589070a/qa/owner-116/OWNER-QUICKSTART.md) 单独核对校验、双端操作和待验列表。#116 集成指南另有下载元数据和文案变化，截图以指定的 #102 为准。

## 交接

本地打开同目录的 REVIEW.html，可切换三个区域并查看原图。橙色标注仅在文档展示，原始 PNG 字节未编辑。[五宽度检查](evidence/review-check.txt) 验证图片、锚点和无外部请求。请 GPT 优先复核缓存缺失复现与输入前的提示位置。下一轮按 Windows、Web、发布工程隔离提交，不改 #116。尚未运行实机手机、系统选择器、读屏器、DPI 和签名安装试验。
