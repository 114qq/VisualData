# 微信普通小程序可行性与平台边界评估 v0.1

**日期：** 2026-12-31  
**状态：** FEASIBILITY DRAFT / 仅研究，不是产品实现或发布承诺  
**目标：** 普通微信小程序（不是小游戏、不是腾讯云 Super App、不是 Godot 导出运行时）  
**关联：** Issue #107；M001 JS 编码器研究 PR #134；P0 owner preview #105 / #116

## 1. 结论摘要

**结论：有条件可行。** VDCode Scan 可以作为独立的原生微信小程序开发。首个可控版本应先实现：

1. 文本输入 → M001 编码 → PNG 生成；
2. 从微信相册选取原图 PNG → 本地像素读取 → M001 解码 → 精确恢复原始字节；
3. 保存图片到相册，并提供系统预览/分享入口。

不建议一开始就做连续实时摄像头识别、任意文件系统浏览、透视照片识别或多卡拼接。先把“创建 → 保存/转发原图 → 从相册读回 → 字节完全一致”打通。

本报告遵守当前项目优先级：P0 Windows + Web + 双语指南 owner preview 仍排第一。PR #116 目前仍为 Draft / owner trial；五个关联 workflow 在其 pinned head 上均显示成功，但这不等于 owner 已验收，也不等于第三方依赖分发许可已清理。Issue #112 仍记录 155 个路径未获分发许可确认。此 P1 报告只做文档研究，不修改 P0 产品代码、主分支或发布包。

## 2. 产品与代码边界

当前批准的产品划分是三个独立产品：

| 产品 | 产品形态 | 平台技术边界 |
|---|---|---|
| VDCode Desktop | Windows 桌面软件 | 保留现有桌面技术与桌面 UI |
| VDCode Web | 浏览器 / PWA | 使用浏览器能力和 Web UI |
| VDCode Scan | 普通微信小程序 | 原生 WXML / WXSS / JavaScript 页面和微信 API |

三个产品只共享经过批准的 M001 字节格式、golden vectors、兼容性规则及未来独立的安全封装规范；不共享 UI、页面路由、文件选择器、相机封装或运行时。

**Godot 不作为普通微信小程序的运行时。** Godot 可继续服务桌面产品；微信端应使用原生小程序结构。这样可以减少运行时适配、包体积和相机/文件 API 的不确定性。

建议的小程序目录边界（仅设计，不在本 PR 创建代码）：

~~~text
miniprogram/
  app.js / app.json / app.wxss
  pages/
    home/
    create/
    decode/
    result/
  core/m001/
    encode.js
    decode.js
    rs.js
    layout.js
    bytes.js
    sha256-provider.js
  adapters/wechat/
    image-picker.js
    image-info.js
    canvas-raster.js
    file-import.js
    image-export.js
  tests/
    golden-vectors/
~~~

`core/m001` 不直接调用 `wx.*`；`adapters/wechat` 才处理微信 API。这样以后更换页面框架或适配其他宿主，不会改变 M001 字节格式。

## 3. 现有 M001 JS 研究成果能复用到哪里

PR #134 新增了独立 JavaScript M001 rev-0 encoder。它已在 Node.js v22.16.0 中通过 4/4 测试：

- 匹配 3 个已提交 A0.1 compact fixtures；
- 匹配由 pinned Python reference 生成的 32 个边界向量；
- 覆盖 G=64/96/128/192、profile 1/3、payload 长度 0、1、max-1、max；
- 使用测试侧独立 GF 乘法核对 205 个 codeword 的零 syndrome。

这是**编码器研究参考实现**，不是可直接复制进小程序的成品。当前模块依赖：

- `globalThis.crypto.subtle.digest("SHA-256", ...)`；
- `TextEncoder`；
- 标准 `Uint8Array` / `DataView`。

小程序目标基础库和 iOS / Android JS 运行时是否同时提供 Web Crypto `subtle` 与 `TextEncoder`，本轮尚未在真实微信客户端验证。**不能假设 Node/Web 能运行就代表微信小程序能运行。**

建议把摘要能力改成注入式 provider，或提供经过测试的纯 JavaScript SHA-256 实现；矩阵 canonical serialization 只包含 ASCII 的 0/1 和 LF，可直接构造字节，避免把 `TextEncoder` 当作硬依赖。后续加密也必须使用成熟方案，不能自创算法；M001 rev 0 本身不加密。

Stage 0 当前进度应标为：**0A encoder parity 已完成；0B decoder + RS correction 尚未完成。** 在独立 decoder 通过 golden vectors 和错误/擦除测试前，不应声称小程序 codec 已具备完整读写互操作能力。

## 4. 三种输入路径的可行性

### 4.1 相册原图：首发优先

候选流程：

~~~text
用户点“从相册读取”
  -> wx.chooseMedia（若目标基础库支持；否则验证 wx.chooseImage 兼容路径）
  -> 指定原图，不主动压缩
  -> 得到临时文件路径
  -> wx.getImageInfo 读取宽、高、格式和 orientation
  -> Canvas 2D 加载原图并读取像素
  -> 本地 M001 matrix decoder
  -> RS 校验/纠错 + SHA-256 + padding 验证
  -> 完整恢复原始 bytes 或明确失败
~~~

关键约束：

- M001 解码必须使用原始像素，不能先把图片转 JPEG、截图压缩或缩小后再读。
- `wx.getImageInfo` 的返回信息包含原始宽高、图片格式及 orientation；必须在采样前统一方向，不能假设相册图片已经是正向。<Link url="https://www-sg.tencentcloud.com/zh/document/product/1219/57745" title="图片选择与 getImageInfo API 参考"/>
- 当前 A1.1 图像读取器只覆盖已知边界/裁切和四个直角方向，不具备任意场景定位或透视矫正。因此首发验收应先限定为 VDCode 自己生成的原图 PNG、完整卡片图或明确裁切的图片；不能宣传“任意拍照都能扫”。
- M001 单卡 rev 0 的最大 payload 是 3313 bytes。文本输入要按 UTF-8 **字节数**计量，而不是字符数；超限必须提示，不能截断或静默拆卡。

### 4.2 相机：接口可行，分阶段实现

小程序相机组件可通过 `wx.createCameraContext()` 操作：

- `takePhoto()` 可得到本地临时图片路径，适合先做“一次拍照 → 进入同一解码流水线”；
- `onCameraFrame()` 可获得实时帧，回调包含 width、height 和 RGBA ArrayBuffer；需要在 camera 组件设置 `frame-size`，并通过 listener 的 start/stop 管理帧监听。<Link url="https://indonesia.tencentcloud.com/zh/document/product/1219/57744" title="CameraContext / onCameraFrame API 参考"/>

建议顺序：

1. 首发先做相册原图；
2. 下一步做一次拍照，复用相册解码 pipeline；
3. 最后才做实时取帧扫描，并限制帧率、处理尺寸和页面生命周期，页面隐藏时停止 listener。

实时帧会增加 CPU、内存、发热、电量、权限和机型差异风险，不应成为首发阻塞项。

### 4.3 文件导入：需要明确“文件”的含义

小程序 API 参考中有 `wx.chooseMessageFile`，其用途是从客户端会话选择文件；同一参考页也列出 `chooseExternalFile`。但该页面属于腾讯云 Super App 文档，明确含有 Super App 扩展库说明，不能把 Super App 专有能力直接当成普通微信小程序能力。<Link url="https://www-sg.tencentcloud.com/zh/document/product/1219/57745" title="文件选择 API 参考"/>

因此：

- 可把“从微信聊天会话选择文件”作为待验证候选；
- 不把 `wx.chooseExternalFile` 当成普通微信已确认能力；
- 不承诺可任意浏览手机文件系统；
- 若首发必须支持任意本地文件，需要先在普通微信开发者工具和真机验证官方 API；验证不通过时，应明确缩小文件导入范围，而不是偷偷引入服务端上传。

**建议首发不把文件导入作为阻塞项。** 首发先完成文本创建和相册原图读取。

## 5. 图像像素读取、文件和内存

### 5.1 Canvas

当前小程序 API 参考已列出新的 Canvas 2D 接口；文档说明旧版 Canvas 接口不再维护。新版通过 SelectorQuery 异步取得 Canvas 节点，再用 `canvas.getContext('2d')` 获取上下文。文档也提醒 Android 上避免过大的 Canvas 尺寸，以免崩溃。<Link url="https://indonesia.tencentcloud.com/zh/document/product/1219/57778" title="Canvas 2D API 参考"/>

实施建议：

- 先用原图尺寸和真实 DPR 建立 Canvas；
- 在设备上验证 `drawImage` / `getImageData` 的实际像素结果、方向和内存占用；
- 优先只保留必要的灰度/采样数据，不复制多份完整 RGBA buffer；
- 对超大图像设置应用级上限，并给出“图片过大，请裁切后重试”的明确提示；
- 不在没有质量实验的情况下任意缩小图片，因为小模块可能在缩放/重采样时丢失。

### 5.2 文件读取

`FileSystemManager.readFile` 在不指定 encoding 时可将文件二进制内容读为 ArrayBuffer；腾讯云小程序 API 参考给出的单文件读取上限为 100MB。这个 API 上限不是我们应采用的产品上限。<Link url="https://www-sg.tencentcloud.com/document/product/1219/57689" title="FileSystemManager.readFile API 参考"/>

建议小程序另设更低的文件字节数和像素数限制，并在 iOS / Android 真机上测量峰值内存。现有桌面 decoder 的 16,000,000-pixel / 16,000,000-byte 限制不能未经测量就照搬到移动端。

### 5.3 PNG 输出与分享

输出必须是无损 PNG，矩阵模块使用整数倍像素、关闭平滑插值，quiet zone 保持完整。完成后可先用系统图片预览，再提供保存相册能力；`saveImageToPhotosAlbum` 需要用户授权 `scope.writePhotosAlbum`。<Link url="https://www-sg.tencentcloud.com/zh/document/product/1219/57745" title="图片预览与保存 API 参考"/>

不应通过 JPEG、聊天软件二次压缩后的图片作为“原始载体”验收对象。

## 6. 运行时、包体与离线要求

- 编码、解码、SHA-256 和 RS 纠错均在本地完成；首发不需要服务器，不上传用户 payload。
- 小程序页面只负责输入、权限、图片选择、结果显示；codec 核心保持纯 JavaScript。
- 参考分包文档列出的限制为单个主包/分包不超过 2MB、所有分包合计不超过 20MB；由于该参考来自腾讯云小程序平台，发布前仍须在普通微信开发者工具中核实当前实际限制。<Link url="https://www-sg.tencentcloud.com/zh/document/product/1219/61748" title="分包加载与体积限制参考"/>
- 当前 M001 JS encoder 体积很小，不需要把 OpenCV、Python runtime 或 Godot runtime 搬进小程序。
- 需要为 SHA-256、UTF-8 编码和图像解码建立独立的运行时能力测试；不要依赖未验证的 Node.js API 或 Web-only API。

## 7. 推荐首发范围与验收

### V0.1 mini-program pilot

| 功能 | 首发决定 | 验收 |
|---|---|---|
| 文本创建 | 做 | UTF-8 bytes ≤ 3313；输出 M001 rev 0 PNG |
| PNG 保存 | 做 | 保存原图，完整 quiet zone，PNG 无损 |
| 相册读取 | 做 | 原图导入后 exact-byte recovery；失败明确拒绝 |
| 相机拍照 | 后续 | 拍照结果复用同一 decoder |
| 实时摄像头帧 | 暂缓 | 单独做帧率/内存/机型实验 |
| 聊天文件导入 | 待 API 验证 | 明确支持的来源和文件类型 |
| 任意手机文件浏览 | 不承诺 | 普通微信能力未确认 |
| 加密 / 密码 / 云端 | 不纳入本阶段 | 另立安全封装规范，不改变 M001 rev 0 |

首发必须通过：

1. 空 payload、中文 UTF-8、包含 NUL 的二进制 payload、3313-byte 边界；
2. 3314-byte 超限明确失败；
3. 输出 PNG 与导入 PNG 的 exact-byte round-trip；
4. EXIF orientation（up / down / left / right）和镜像方向测试；
5. 原图与压缩图对比，明确首发只承诺原图；
6. 图片损坏、错误尺寸、错误 Header、RS 超界、SHA-256 不匹配时不输出部分 payload；
7. iOS 和 Android 真机测试；开发者工具通过不能替代真机验收；
8. 无网络状态下创建和读取均可完成。

## 8. 风险与未决问题

| 风险 | 等级 | 处理 |
|---|---|---|
| 小程序是否提供 `crypto.subtle` / `TextEncoder` | 高 | 真实微信运行时能力探针；不支持则注入纯 JS SHA-256 / UTF-8 provider |
| JS decoder / RS correction 尚未完成 | 高 | 先完成 Stage 0B，再做小程序读回 |
| Canvas 像素读取内存与性能 | 高 | 先做最小真机 spike；设资源上限 |
| 当前图像 reader 不支持任意透视照片 | 高 | 首发限定原始 PNG / 完整卡片图；后续独立研究定位与 homography |
| 普通微信文件选择范围 | 中高 | 先确认 `chooseMessageFile` 的真实行为；不依赖 Super App 专有 API |
| EXIF 方向与平台差异 | 中 | 读取 orientation 并统一矩阵方向 |
| 包体积限制 | 低 | 纯 JS、无大依赖、按需分包；发布前核实 |
| 相册保存权限 | 中 | 用户主动点击保存，按需申请权限 |

## 9. 下一步任务顺序

1. **P0 不变：** 先由项目负责人完成 #116 owner trial，并由负责人/专业人员处理 #112 的第三方分发许可阻塞。五个 CI 成功不等于法律清理或发布批准。
2. **Stage 0B：** 独立 JavaScript M001 matrix decoder + RS error/erasure correction + fail-closed tests；与现有 Python reference 对齐。
3. **WeChat runtime spike（仍隔离）：** 在普通微信开发者工具及 iOS/Android 真机验证 SHA-256 provider、UTF-8、Canvas 2D getImageData、EXIF 方向和文件选择能力。
4. **Stage 1：** 原生小程序完成文本创建 + 相册原图读取，不加入实时扫描、云端或加密。
5. **Stage 2：** 单次相机拍照；之后再评估连续帧和文件来源。

**最终判断：** 普通微信小程序可作为独立的 VDCode Scan 产品推进；最稳妥的首发路径是“文本创建 + 相册原图读回”。当前 JS encoder 是重要的跨语言基础，但还不能直接作为小程序完整 codec。先补齐 decoder，再做真实微信运行时 spike，避免把浏览器可运行误当成小程序已兼容。

## 10. 参考资料与适用边界

以下链接用于本轮 API 形态交叉核对。部分页面来自腾讯云小程序 / Super App 文档，不等同于普通微信官方文档；页面中出现的 Super App 扩展能力不自动视为普通微信能力。实际实现前必须以当前微信公众平台开发者文档、开发者工具和真机结果复核。

- [图片选择、getImageInfo、chooseMessageFile、预览和保存](https://www-sg.tencentcloud.com/zh/document/product/1219/57745)（页面标注 2026-09-22 更新）
- [FileSystemManager.readFile](https://www-sg.tencentcloud.com/document/product/1219/57689)
- [Canvas 2D](https://indonesia.tencentcloud.com/zh/document/product/1219/57778)（页面标注 2026-03-20 更新）
- [CameraContext / onCameraFrame / takePhoto](https://indonesia.tencentcloud.com/zh/document/product/1219/57744)（页面标注 2025-11-26 更新）
- [分包加载](https://www-sg.tencentcloud.com/zh/document/product/1219/61748)（页面标注 2025-09-16 更新）
- [API 概览中的 showShareImageMenu](https://www-sg.tencentcloud.com/zh/document/product/1219/68012)
