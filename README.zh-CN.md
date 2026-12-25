# VisualData

**VD码（VDCode）——让图片成为信息的载体。**

VD码是本项目实验性视觉编码体系的正式名称。[命名公告](ANNOUNCEMENT.md)。

**视觉信息编码与传输开放研究项目**

[English](README.md)

研究如何将完整数字信息转换为可见图形，经打印、拍照、截图或复印后无损恢复，不依赖中心服务器。以 AI 提示词分享为首个应用，长期扩展至通用文件与纸质档案。

## VDCode Prompt 桌面原型

本地运行的普通模式桌面原型（实验性）：安装 `requirements-decoder.txt` 后运行 `python vdcode_prompt_app.py`。可导入 UTF-8 文本、生成 PNG、解码 VDCode 图片并导出精确恢复字节。当前没有密码加密、多图分块或云端功能；请勿将其视为已完成的跨平台正式发行版。

## VD码解码入口

参阅 [AI 解码指南](AI-DECODE.md)。克隆仓库，安装 `requirements-decoder.txt`，运行 `python decoder.py image.png`。使用 `python make_vdcode.py prompt.txt card.png` 生成自描述卡片。新增程序处于实验阶段，运行验收尚待完成。

## 核心问题
在明确的物理信道条件与可靠性约束下，单位面积能够无损恢复多少信息？

## 研究体系
- [科学基础](foundations/README.md)：信息论、编码理论、光学、色彩、统计。
- [数学模型](models/README.md)：容量、物理信道、优化。
- [技术方法](methods/README.md)：黑白、灰度、颜色、形状、方向、纹理。
- [算法原理](algorithms/README.md)：编解码、伪代码、适用条件。
- [参考文献](references/README.md)：论文、标准与已有技术。
- [科研规范](research/README.md)、[研发路线](ROADMAP.md)、[协议草案](specification/overview.md)。

原理 → 模型 → 方法 → 算法 → 实验 → 协议 → 参考实现 → 应用。实验程序可以随时编写，不限定编程语言。

当前为实验阶段，容量与恢复率尚未验证。通用 AI 不保证直接解码，必要时使用兼容解码器。先以标准二维码分块建立对照基准。

许可证：Apache-2.0。

## 多AI科研协作 / Multi-AI collaboration
[AI统一入口](AGENTS.md) · [科研接力状态](RESEARCH_STATE.md) · [协作协议](collaboration/PROTOCOL.md)。研究不绑定AI供应商；实验必须保留可复现证据，历史报告不等于独立复现。
