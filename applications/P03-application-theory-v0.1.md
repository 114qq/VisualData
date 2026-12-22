# P03 — VDCode 应用层初版理论 / Application-layer concept v0.1

状态：proposed 理论草案；非稳定协议、非安全审计、非已验证性能。基线为 M001 revision 0；本文不修改其线格式。

## 0. 核心主张
VDCode 的应用价值是：把有明确类型、长度、完整性与可选安全属性的数字对象，封装为可离线传递、由兼容解码器精确恢复的视觉载体。视觉图案只是载体，不是加密算法、身份认证机制或云端同步服务。打印、截图、拍照、压缩、裁切属于不同信道，必须分别测量。

## 1. 分层理论
1. 应用对象层：Prompt、对话导出、图片/文件、结构化卡片。
2. 安全层（可选）：发送者签名、接收者加密、口令、密钥派生与轮换。
3. 容器层：对象类型、版本、长度、分块清单、媒体类型、可选元数据。
4. 数据处理层：适用时无损压缩、分块、纠错、完整性校验。
5. 视觉映射层：字节映射为 VDCode 图案。
6. 信道层：屏幕、截图、转发、打印、复印、拍照、图像压缩与裁切。

流程：对象 → 规范化序列化 → 可选压缩 → 可选签名/加密 → 容器/分块 → ECC → VDCode → 信道 → 解码/ECC → 认证/解密 → 解压 → 精确对象字节。

加密顺序：先压缩后加密；密文通常不可有效压缩。只使用标准 AEAD、标准签名和成熟 KDF，不自创密码算法。每个密钥下 nonce 必须唯一；认证标签须覆盖关键头字段或其规范化摘要。SHA-256 只用于完整性核对，不证明发送者身份。

## 2. 安全属性边界
| 属性 | 可用机制 | 不能误称 |
|---|---|---|
| 保密 | 标准 AEAD 加密 | 图案难看懂不等于加密 |
| 篡改检测 | AEAD tag / 签名 | SHA-256 不认证来源 |
| 来源证明 | 数字签名及可信公钥 | 显示姓名不是身份认证 |
| 偶然错误恢复 | ECC、重传/多块 | ECC 不提供保密 |
| 可撤销/过期 | 受控在线密钥或策略 | 纯离线静态图片无法远程撤回 |

攻击者可复制、拍摄、分析和转发图案。安全性来自密码学和密钥管理，而非视觉编码。

## 3. 应用 A：AI Prompt 分享卡（建议首发）
作者输入 prompt，附标题、用途、变量、示例与许可说明；生成卡片；接收者用兼容解码器恢复原始文本和元数据。
最小对象字段：schema_id/version、title、description、prompt 原始字节与显式编码、可选 variables/examples/license、长度、digest、可选签名。
解码文本默认只作为不可信数据预览，不自动执行工具、不打开 URL、不运行代码。签名只证明受信公钥签署了字节，不证明 prompt 安全。需验证用户是否愿意扫描专用码，不能预设优于二维码或链接。

## 4. 应用 B：加密对话/私密图片载荷
目标限定为“将对话导出或图片文件加密后编码为一张或多张视觉图像”，不是实时聊天协议。
流程：用户明确选择内容和附件（默认排除隐藏系统提示、账户数据、令牌及未选附件）→ 规范化导出（角色、时间、附件字节/引用、编码）→ 可选无损压缩 → 接收者公钥加密或随机密钥经独立安全渠道交付；口令模式使用标准 KDF → AEAD 加密并认证容器头、类型、长度、分块清单与版本 → 密文分块、纠错、VDCode 渲染 → 接收方解码全部块、校验顺序/长度/认证标签 → 解密还原。
威胁包括图像复制/丢失/替换/裁切/重排/重放、元数据泄露、密文篡改、口令猜测、压缩炸弹、恶意文件和密钥泄漏。限制像素、块数、解压后字节、解压比、KDF 内存/时间。认证失败不得向应用层交付明文。
限制：VDCode 不负责密钥协商、联系人验证、撤回、已读回执或前向保密；静态图片无法阻止截图和再次分享；密文长度、块数、时间、发送者标签仍可能泄露元数据。大图片/长对话可能需要多块，不能承诺单图容量。不得把“加密文件导出”宣传为“安全聊天”。

## 5. 应用 C：图片/文件离线携带
把小图片、PDF、文本或配置文件按原始字节封装并分块。每块记录 object_id、序号、总块数、长度、版本和完整性信息；接收端验证完整集合后才输出原文件。大型文件比较 VDCode 多图、分块二维码和常规文件传输的总面积、时间和错误率。

## 6. 应用优先级
| 场景 | 价值假设 | 障碍 | 建议 |
|---|---|---|---|
| Prompt 分享 | 易演示、低数据量、离线传播 | 用户体验/专用解码器 | 第一优先 |
| 加密对话/私密图片 | 密文可经公开图像传播 | 密钥交付、容量、多块可靠性 | 第二阶段先做威胁模型 |
| 离线文件/图片 | 无中心服务器 | 载荷大、重组和介质可靠性 | 第三阶段 |
| 纸质档案 | 离线长期携带 | 老化、跨代解码、格式寿命 | 研究方向 |
| 设备配置/配对信息 | 无网初始化 | 凭据泄露/恶意配置 | 暂缓敏感用途 |

## 7. 容量与可靠性指标
令 B_user 为完整序列化对象中真正交付的用户字节数，A 为全部卡片物理总面积，T 为端到端耗时，P_exact 为在预声明设备/光照/打印/压缩条件下完整字节精确恢复概率。净可靠密度 D=B_user/A。优化目标不是单纯提高理论位数，而是在 P_exact≥p0、面积、时间、解码资源和隐私约束下最大化效用。报告完整恢复率、拒绝率、错误输出率、块重组成功率、面积与延迟；错误输出单独统计。
与标准二维码分块对照时，匹配源对象、总面积、纠错目标、打印/显示条件和设备；比较端到端表现，不只比较单元理论位数。

## 8. 应用容器草案（不改 M001）
Object envelope：类型、版本、编码、长度、payload digest。
Security envelope：算法标识、nonce、KDF 参数/盐或接收者密钥封装、认证标签/签名。
Fragment manifest：object_id、index/count、长度、顺序、每块完整性。
状态：上述容器为未来研究。M001 字节完整性通过与密码认证是不同的状态；明文模式明确标记为未认证来源，预期加密模式必须在认证成功、全部长度与资源约束通过后才能交付；认证失败不得降级为明文。多块缺失、冲突或资源超限均不得交付对象。具体状态机仍待版本化审查。
资源限制：最大像素、块数、输入/输出字节、解压比、KDF 资源和处理时间。
先用现有 M001 承载小型 envelope 验证体验；若容量/多块不足，再独立提案新视觉方法，完成版本化、测试向量和互操作验证后再考虑冻结。

## 9. 分阶段计划
P03.0 需求与威胁模型：定义用户故事、资产、攻击者、信任边界、失败处理、隐私默认值；盘点二维码分块、加密容器和安全分享现有方案。
P03.1 Prompt MVP：规范化序列化、测试向量、单卡容量、多卡边界、精确 round-trip、不可信内容防护。
P03.2 加密载荷原型：成熟 AEAD/KDF、密钥交付模型、外层元数据分析；安全审查前不宣传安全聊天。
P03.3 多块文件：丢块、重复块、乱序、混入其他对象和损坏块测试；与 tiled QR 同面积对照。
P03.4 用户与物理验证：屏幕/截图/压缩先行，再预注册打印拍摄；跨设备测恢复率、时间、面积和错误输出。

## 10. 当前结论与未知
已知：截至独立审查提交 0702746dd87fe30ded3a1ebeb0c476c345c9e110，M001 Profile 3 的四个软件载荷边界（191、637、1306、3313 字节）及超出一字节的拒绝已在生成的数字图像测试中复现，Prompt 原始字节回归也已通过。Windows 打包与同机运行证据见 #22 / PR #23；干净 Windows、实际 Godot 导出、打印/拍照、其他信道、用户采用及相对 QR 优势仍需分别验证。协议仍为 pre-v0.1，密码模式是设计提案。本文是理论初稿，不是产品规格、密码学审计或性能承诺。

## 11. 本轮建议决策
1. Prompt 分享卡作为首个应用闭环。
2. 同步研究“加密文件作为 VDCode 密文载荷”，但不称作安全聊天。
3. 长对话和图片先按多块文件传输研究，不假设单图足够。
4. Codex 独立审查需求与威胁模型后，再确定 MVP。
5. 不改 M001 线格式、不更改解码器默认值、不冻结协议。


## 12. 用户确认的长期战略：全部应用，商业化优先

战略决策（2026-12-22）：VDCode 长期覆盖 Prompt、加密对话/图片、通用文件、多图传输与离线档案；研发顺序优先选择最容易验证用户需求、形成可交付产品和收入的切入点。该决策不代表所有应用同时开发，也不降低安全与物理验证门槛。

### 12.1 产品组合，而非单一用例
- **创作者入口产品**：Prompt/AI 工作流卡片的创建、预览、分享、收藏与版本管理；作为最快的用户需求和付费意愿验证入口。
- **安全载荷能力**：对话导出、私密图片/文件的本地加密与 VDCode 封装；先做安全设计和离线原型，再评估商业化。
- **离线传输能力**：多卡分块、重组、损坏检测与跨设备兼容；作为中长期差异化技术。
- **档案与企业能力**：纸质/离线归档、批量生成、审计和长期可读性；需独立验证企业需求与保存周期。

### 12.2 商业化优先级的决策原则
不以“技术最酷”作为首要排序。每个候选产品按以下维度评估：用户痛点强度、使用频率、现有替代方案、首次使用摩擦、可验证付费意愿、获客渠道、单位服务成本、隐私/合规风险、技术成熟度。优先做无需等待打印/拍照物理验证即可测试价值的数字端 MVP，但必须清楚标注实验性 VDCode 解码支持范围。

### 12.3 建议的商业化路径（假设，待验证）
1. **免费体验入口**：本地生成/解码小型 Prompt 卡；无需账号即可试用，减少隐私和注册摩擦。
2. **创作者/专业版**：模板库、批量卡片、版本历史、品牌化导出、团队共享等潜在付费功能；只有在访谈和行为数据支持后才开发。
3. **开发者/企业工具**：SDK、批量编解码、离线分发、内容包与可审计工作流；取决于可靠性和互操作验证。
4. **安全与文件产品**：在完成独立密码学审查、密钥管理设计和端到端测试后再考虑收费发布，不能以“视觉隐藏”作为安全卖点。
5. **长期传输/档案产品**：在多块可靠性、物理信道、介质寿命和标准兼容性得到实证后再扩大承诺。

不预设订阅制、价格、市场规模或商业成功。通过用户访谈、落地页/原型测试、留存与真实付费意愿验证，不把浏览量或点赞当作产品市场契合。

### 12.4 调整后的 P03 路线与决策门

**P03.0 — 商业机会与风险基线（当前）**
- 对 Prompt 分享、加密对话/图片、离线文件、纸质档案分别定义目标用户、任务频率、当前替代方案和未满足需求。
- 形成竞争矩阵：二维码/分块二维码、链接/云盘、加密归档、密码管理/安全分享工具。
- 访谈目标用户或做低成本概念测试；记录反对意见，不诱导用户认可。
- 交付：机会排序、威胁模型、明确“不做什么”的清单。

**P03.1 — 商业化最小产品：Prompt/工作流卡**
- 验收先以数字图像/本地文件为主；确认现有 M001 CLI/卡片生成脚本的干净环境运行、真实容量上限和错误处理。
- 实现范围由 Codex 审查和用户批准后确定：创建、精确解码、预览、复制/导入、可选元数据；不自动执行 prompt。
- 对照标准二维码和普通链接，测试完成任务时间、成功率、首次使用摩擦和用户偏好。
- 交付：可演示原型、安装说明、测试向量、用户反馈；不宣称打印/拍照鲁棒性。

**P03.2 — 创作者生态与付费意愿验证**
- 测试模板、收藏、版本、批量生成、品牌卡和团队共享是否解决真实问题。
- 先用可点击原型/手动服务验证付费意愿，避免过早建设账号、云端同步和复杂后台。
- 评估隐私默认值、数据留存和删除机制。

**P03.3 — 加密载荷**
- 对话/图片作为文件加密，不称为实时安全聊天。
- 明确密钥分发、恢复、轮换、丢失处理、元数据泄漏与威胁模型。
- 使用成熟密码库和标准算法；独立安全审查、负向测试和资源限制通过前不对外发布安全承诺。

**P03.4 — 多卡文件传输**
- 实现分块清单、乱序/重复/缺块/跨对象混入检测和完整性验证。
- 与同面积 tiled QR、普通文件传输对比端到端成本。
- 以实际用户需求和测量结果决定是否继续投入。

**P03.5 — 物理信道与档案**
- 屏幕、截图、社交平台压缩、打印、拍照分别预注册测试。
- 评估介质老化、长期格式可读性、跨实现互操作和档案维护成本。

### 12.5 商业化阶段的停止/继续标准
每一阶段在投入下一阶段前回答：
- 谁是明确用户，用户现在如何完成同一任务？
- VDCode 是否显著降低成本、提高隐私/离线能力或改善体验？
- 用户是否重复使用，是否愿意付费或推荐？
- 与 QR/链接/云盘相比，VDCode 的独特价值是否被实测证实？
- 现有技术和安全边界是否允许作出该项产品承诺？

若 VDCode 没有带来可测量的用户价值，应调整产品形态，而不是靠增加编码复杂度制造进展。


## 13. First product scope decision — VDCode Prompt v0.1
The project owner has narrowed the first application MVP to direct, exact prompt-text conversion. Input is the original prompt text; encoder payload is its UTF-8 bytes; decoder output is the recovered original bytes/text. Do not introduce VDCC JSON wrapping, metadata, Schema/JCS validation, author fields, signatures, encryption, or multi-image chunking in the first executable plain-mode MVP. The later owner-approved optional password milestone in §14 is independent of plain byte fidelity and requires its own reviewed envelope and security gates. Preserve whitespace, line endings, punctuation, Markdown, code, emoji and Unicode code points exactly; never normalize or silently truncate. Oversize input must be rejected with a clear measured-size message. Decoded content is inert text and must never auto-execute. The prior VDCC work is deferred future research. See `applications/VDCode-Prompt-v0.1-scope-decision.md`.


## 14. Optional password-protected prompt sharing
The owner added optional encryption to VDCode Prompt: plain mode encodes exact prompt UTF-8 bytes; password mode encrypts the original bytes first, then encodes the encrypted binary envelope using existing M001. Password is shared out-of-band and never stored in the code. Use only reviewed standard KDF/AEAD implementations and a versioned bounded envelope; candidate choices (Argon2id/scrypt and XChaCha20-Poly1305/AES-256-GCM) require platform/library review and are not frozen. Arbitrary user-supplied cipher code is not accepted. Imported declarative profiles may be considered later under a strict allowlist. Encryption overhead reduces capacity. Wrong password/tampering must fail closed; decoded plaintext remains inert. No implementation or security validation is claimed. See `applications/VDCode-Prompt-v0.1-scope-decision.md`.

The independent architecture review proposes explicit expected-mode selection before a protected decode. Plain UTF-8 can contain the proposed ASCII magic marker; authentication or parsing failure in encrypted mode must never fall back to plain output. Authenticated-under-key status is separate from sender identity, and the existing M001 digest is a transport integrity check. Profile selection, bounded parsing, key/nonce management, resource limits, stale-output handling and multi-card authentication remain review gates. See [Codex independent review #21](P03-codex-architecture-review-v0.1.md).
