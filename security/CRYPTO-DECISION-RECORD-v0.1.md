# 加密设计决策记录 v0.1

**#108 · 提议优先评估 A。未批准、未实施、未做性能或安全验证。** 以 [7194058](https://github.com/114qq/VisualData/commit/71940589dad9eb58b82ce35c24534aff9ed3f761) 为本轮文档基线，以 [#106 固定预览](https://github.com/114qq/VisualData/commit/8eb563ed7c25863f60308fb816634cf9015d2405) 为产品参照。当前 M001 rev-0 是明文，公开 SHA-256 只供校验。0.1 的所有者验收和发行审查优先。此记录不承诺加密功能、推出日期、付费权益或法律结论。

相关文档包括[威胁模型](VDCode-THREAT-MODEL-v0.1.md)、[封套结构与容量](VDCode-ENCRYPTION-ARCHITECTURE-v0.1.md)以及[密钥生命周期与恢复](KEY-MANAGEMENT-RECOVERY-v0.1.md)。

## 1. 两个候选

两者都只考虑小文件，一图一条完整消息。独立随机 256 位 DEK，随机盐和口令派生的 256 位 KEK。分别保护密钥与正文，保留完整认证标签，认证后才交付明文。算法选择必须在解码前由唯一的 profile 确定。两个方案都是评审选项，本轮不注册编号。

| 维度 | A · Argon2id + AES-256-GCM | B · Argon2id + XChaCha20-Poly1305 |
| --- | --- | --- |
| 接口依据 | [NIST SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final)与 [RFC 5116 §5.2](https://www.rfc-editor.org/rfc/rfc5116.html#section-5.2) | [libsodium 的 XChaCha20-Poly1305 接口](https://doc.libsodium.org/secret-key_cryptography/aead/chacha20-poly1305/xchacha20-poly1305_construction)，不将其与普通 ChaCha20-Poly1305 混用 |
| nonce 与标签 | 每次操作 12 字节唯一 nonce，16 字节标签 | 每次操作 24 字节唯一 nonce，16 字节标签 |
| 取舍 | 浏览器有 AES-GCM 接口，Python 有成熟实现。固定开销较小，需要严守每密钥 nonce 唯一性 | 较长 nonce 更便于随机生成，跨平台可考虑同一库。每封套多 24 字节。浏览器通常需要另带本地模块，需核对供应链、体积和宿主兼容性 |
| 进入下一阶段的条件 | 低端设备能完整执行统一 Argon2id 参数，两个独立实现产生相同字节，桌面与浏览器都可离线验证 | 若 A 的平台库或运行环境不符合要求，再评估 B。必须证明库在目标端完整支持同一参数和接口，不能假定能直接互换 |

推荐先评审 A，主要依据是 P0 的 Windows 与浏览器互读和容量成本。主要未决问题在于跨端口令派生。两者均不能解决秘密丢失、受控终端或离线重放。更换 AEAD 也不能自动降低 KDF 的内存占用。

## 2. 口令 KDF 决策

| 选项 | 明确记录的参数和依据 | 兼容性决策 |
| --- | --- | --- |
| Argon2id | [RFC 9106 §4](https://www.rfc-editor.org/rfc/rfc9106.html#section-4) 第二组建议作为待测起点。版本 0x13，内存总量 65,536 KiB，3 次迭代，4 条 lane，16 字节随机盐，32 字节输出。禁止隐含后端默认参数 | 首选基准。实际峰值还含图片、WASM、线程和复制开销。尚未在本项目的目标机测量。库能运行 Argon2id 不代表能精确表达该组合 |
| scrypt | [RFC 7914](https://www.rfc-editor.org/rfc/rfc7914.html) 规定算法及参数。需明确 N、r、p、盐和输出长度，在计算和分配前检查组合及整数范围 | 仅在有成熟实现、可承受内存并获得独立评审后另立 profile。禁止读取 A 时改用 scrypt。未选定成本 |
| PBKDF2 | [RFC 8018](https://www.rfc-editor.org/rfc/rfc8018.html) 给出定义。若确实需要兼容分支，须显式绑定 HMAC-SHA-256、迭代数、随机盐及输出长度 | Web Crypto 和 Python 有现成接口，但不提供前两者的内存成本特性。暂不推荐作为默认或无提示回退。新建兼容 profile 需评估降级风险并另行批准 |

只允许评审通过的精确参数组合，解析阶段拒绝极端成本和重复字段。设备资源不足就明确停下。不得按设备静默降档，也不得为了打开未知卡而依次试多个算法。不得用普通 SHA-256 或自制循环代替口令 KDF。

## 3. 平台矩阵

下表是 API 文档层面的候选能力，**全部缺少本产品的运行证据**。未安装密码库、未改构建流程、未做小程序工程。

| 平台 | AES-GCM 与 XChaCha | Argon2id、scrypt、PBKDF2 | 需要验证的阻塞项 |
| --- | --- | --- | --- |
| Windows / Godot 4.6 | [AESContext](https://docs.godotengine.org/en/4.6/classes/class_aescontext.html) 文档列出 ECB/CBC，单独使用不能提供所需 AEAD。A 考虑受控的本机库，B 可评估 libsodium | 三者都要选定库与准确 API，不假定引擎内置支持 | 进程边界、密钥复制、无秘密命令行、崩溃清理、原生依赖来源及打包声明 |
| Windows / Python 辅助程序 | A 可评估 [pyca/cryptography 的 AESGCM](https://cryptography.io/en/stable/hazmat/primitives/aead/)。B 要求明确实现 XChaCha 的库 | [cryptography 的 KDF](https://cryptography.io/en/stable/hazmat/primitives/key-derivation-functions/)列出 Argon2id、Scrypt 和 PBKDF2HMAC。另有 [Python 3.11 hashlib](https://docs.python.org/3.11/library/hashlib.html) 的 scrypt 和 pbkdf2_hmac，实际能力与构建有关 | 固定库和后端版本，验证支持范围与内存预算。现有 codec 的 CPython 版本无法单独证明这些能力 |
| 浏览器 / 离线 Web | A 使用 [Web Crypto](https://www.w3.org/TR/WebCryptoAPI/) 的 [AES-GCM 参数](https://developer.mozilla.org/en-US/docs/Web/API/AesGcmParams)。B 需另外评估本地 WASM 或等价受维护库 | [deriveKey](https://developer.mozilla.org/en-US/docs/Web/API/SubtleCrypto/deriveKey) 有 PBKDF2。不得假定有原生 Argon2id 或 scrypt。二者均需专门的离线实现和兼容验证 | 安全上下文、Worker 终止、WASM 内存、CSP、跨源隔离、所有目标浏览器及离线重载。禁止临时下载执行模块 |
| 原生普通微信小程序 | 两套均未知，无安全随机源和 AEAD 的已验证实现记录 | 三套均未知，不能假设具备浏览器同名 API | 所有者已暂停。将来恢复时须另查官方资料、基础库版本、包体、内存及真实设备。此处不作可用性推断 |

### 库与发行材料

- A 的 Python 候选 [cryptography 许可](https://github.com/pyca/cryptography/blob/main/LICENSE)提供 Apache 或 BSD 路径。评审固定版本、后端支持、OpenSSL 与其他内含库的实际构建、源码、归属与更新机制。需另选能准确表达 Argon2id 参数的浏览器实现，两者不得依靠同一层封装互相自证。
- B 参考 [libsodium AEAD](https://doc.libsodium.org/secret-key_cryptography/aead)、[口令派生接口](https://doc.libsodium.org/password_hashing/default_phf)及 [libsodium.js](https://github.com/jedisct1/libsodium.js)。包装库的口令函数只在 sumo 构建中提供。不能把 opslimit、memlimit 与 RFC 的 t、m、p 直接视为同一组参数。若接口不能精确表达目标 profile，不纳入该 profile。
- [libsodium 核心许可](https://github.com/jedisct1/libsodium/blob/master/LICENSE)与 [JS 包装层许可](https://github.com/jedisct1/libsodium.js/blob/master/LICENSE)分别核对。未来按实际锁定的版本保存原文、源码校验值、许可证清单、WASM 构建工具及静态组件来源。审核维护活跃度、发布签名、漏洞通知与升级责任。当前未选定依赖或宣告许可兼容。

## 4. 迁移与独立验收顺序

1. **本轮仅交文档。** 明确既有 M001 rev-0 保持永久可读、当前不加密、未知格式拒绝、任何旧文件不自动重写。新载体的外层标记、封套 magic、版本和 profile 编号仍未分配。禁止仅根据旧卡恢复出的正文前缀分流。
2. **批准前评审。** 所有者决定目标平台、可容忍的长度泄露、恢复策略与最低支持设备。独立安全评审人先检查威胁边界、使用成熟库的组合、随机源、用途分离、认证顺序、口令字节约定和资源上限。未通过则停止。载体和稳定格式变更另行授权。
3. **标准向量与规范审读。** 在任何产品实现之前，独立团队按批准的候选规范建立可公开的确定性向量集，先核对标准与上游向量，再由两个独立实现交叉验算。为每个向量固定合成输入、口令字节、盐、两枚 nonce、测试 DEK、参数、AAD、封装结果、完整制品和预期输出或拒绝原因。固定随机量只能由隔离测试提供，生产入口一律不接收。当前未生成向量。
4. **经授权后才做隔离原型与设备基准。** 选定低内存手机、普通手机、Windows 和三类目标浏览器，记录硬件、系统、版本、可用内存和后台状态。分别报告冷启动和多次重复运行的原始耗时、中位数、P95、峰值内存、界面停顿、取消延迟与失败数。测量派生、整图读取和完整恢复，覆盖低内存、取消和恢复前后台。预算由所有者和评审人预先确定，无法满足则延期或缩小支持范围。
5. **兼容和拒绝测试。** 现有明文金样、带未来前缀的旧二进制、空文件、任意字节、BOM、组合文字、每种容量边界和超限值。双向验证所有受支持平台。逐项覆盖错误口令、密钥和标志、头部或密文变化、缺失标签、截断、尾随数据、未知版本、过高资源请求、重复读取、重放、换图和迟到回调。要求无部分输出、无陈旧结果、无隐式降档、无秘密日志。
6. **上线前再次独立审查。** 审核实际依赖、可复现构建、平台矩阵、日志和崩溃清理、旧读码器明确拒绝新卡、新读码器准确恢复旧卡。如后续 profile 迭代，仅应由用户明确选择重封装，在新文件验证后仍保留旧原件。无旧密钥就不能承诺迁移。所有者另行决定是否进入发行流程。

### 4.1 进入产品实现前的必要证据

- **旧路径分流。** 对任意合法 M001 rev-0 字节串，逐字节恢复结果必须与旧实现一致。测试集覆盖空输入、任意二进制前缀、恰好等于未来内层 magic、以其开头并紧接看似完整封套的旧文件和最大容量。只有独立批准的外层载体标记能进入新路径。未知外层或未知 profile 必须明确拒绝，不得尝试降级。本轮不分配标记值。
- **独立向量。** 在批准产品实现前，须有至少两个独立团队或实现者依据同一公示规格分别产生的参考实现与逐字节一致的结果。同一库的两个包装层不能算独立实现。核对口令的 Unicode 编码、空正文、两次 AEAD 的各自 AAD、密文、标签和最终封套。篡改、错口令和截断必须在两端都拒绝且不交付明文。当前仅提出门槛，不授权编写参考实现或执行密码测试。
- **设备门槛。** Argon2id 的 64 MiB、3 次迭代、4 条 lane 仅来自 RFC 9106 候选参数。若将来选用，固定整个参数组。宣布支持前，必须实测目标低内存设备上的峰值内存、取消响应和恢复前后台行为。无法满足时明确不支持，禁止静默切换到 scrypt 或 PBKDF2。

## 5. 交接与待决定项

- **所有者**决定旧版和受保护载体的产品区分、是否接受弱设备不支持，以及是否只保留口令恢复模式。建议暂不增加第二恢复入口。
- **GPT 和独立安全评审人**优先核查旧卡前缀兼容、两个 AEAD 操作的上下文绑定、跨平台 Argon2id 参数一致性、标准向量来源及低内存验收预算。文档作者不替代独立评审。
- **工程团队**在批准后才选择锁定版本，列出声明和独立实现，提出测试向量及压力测试计划。任何将来实现使用独立任务和分支。当前仅做文档完整性检查，见[检查记录](evidence/document-check.txt)与[清单](evidence/manifest.json)。没有密码学或物理实验结果。
