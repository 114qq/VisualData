# M001 revision 0 兼容性技术规范 v0.1

**English title:** M001 Revision 0 Compatibility Specification  
**状态：DRAFT FOR REVIEW（待审草案）**  
**规范对象：** M001 / method ID 1 / layout revision 0 / binary alphabet / ECC profiles 1 and 3  
**源码基线：** main commit `71940589dad9eb58b82ce35c24534aff9ed3f761`  
**本文件性质：** 从实际参考实现和已提交测试记录提取的兼容性规范草案，不是已经批准、冻结或发布的公共标准。

> 本文件的目标是让不同开发者、AI 和编程语言能够实现相同的 M001 字节到矩阵映射。它不证明该格式已经过独立完整互操作验证，也不代表打印、相机、透视或任意环境下的可靠性保证。若发现文档与锁定源码不一致，应先记录差异并审查，不得自行改变现有格式。

## 1. 范围与版本术语

### 1.1 本规范描述什么

M001 是一个把任意输入字节映射为黑白二进制空间矩阵的单卡载体方法。当前实现支持：

- 方法编号（method ID）：1。
- 矩阵布局修订号（layout revision）：0。
- 每个数据单元：1 bit，黑白两态。
- ECC profile：1 和 3。
- 输入：任意字节序列，包括空数据、UTF-8、BOM、CRLF、零字节及非 UTF-8 二进制。
- 输出：一个确定性的二进制矩阵；应用可进一步将矩阵渲染为 PNG。

当前 M001 基线不包含压缩、加密、文件名、应用层容器、多卡分片或网络传输协议。数据区内的 SHA-256 是无密钥损坏检测字段，不是发送者身份认证。

### 1.2 不得混淆的版本字段

| 名称 | 当前值 | 含义 |
|---|---:|---|
| layout revision | 0 | 矩阵布局/头部修订号，写入 H0 |
| method ID | 1 | 二进制空间矩阵方法编号 |
| ECC profile | 1 或 3 | 数据区的 RS 交织/置换配置 |
| A0.1 | 实验版本标签 | 确定性编码/矩阵参考程序版本，不写入 H0 |
| A1.1 | 实验版本标签 | 已记录的数字图像读取实验版本，不写入 H0 |
| 应用版本 | 独立管理 | Windows、Web、微信客户端各自发布版本 |
| 未来 Envelope 版本 | 尚未批准 | 数据保护层版本，不得冒充 M001 revision |

未知 method ID、未知 layout revision、未知 profile 或不支持的 G 值必须拒绝，不得猜测或静默回退。

### 1.3 本规范不分配新格式

本文件不分配 method ID 2、不分配 profile 4、不定义 M002、不改变现有 H0 字段，也不授权修改生产编码器、解码器或默认 profile。任何扩展都必须另行提出版本与兼容性审查。

## 2. 分层边界

当前实现的数据路径为：

~~~text
原始 payload bytes
  -> SHA-256 + 零填充 frame
  -> RS(255,223) 编码
  -> 跨块交织
  -> profile 置换
  -> MSB-first 位序列
  -> M001 二进制矩阵
  -> 灰度光栅 / PNG 文件（应用层）
~~~

必须区分以下对象：

1. **Payload：** 用户原始字节。M001 不解释其文本、文件类型或语义。
2. **M001 matrix：** 本规范定义的黑白单元矩阵，是编码载体本身。
3. **Raster / PNG：** 把矩阵单元渲染为像素并保存的图像表示。PNG 压缩流、PNG 元数据和外围说明文字不属于 M001 矩阵协议。
4. **Card presentation wrapper：** 可在矩阵外增加标题、说明和留白；它是应用排版，不得混入 M001 载体定义。
5. **Transport：** 文件附件、相册、GitHub、微信分享等传播方式，不改变 M001 字节格式。
6. **Protection / future container：** 加密或其他数据保护层若获批准，只能作为独立、版本化的上层字节封装；不得改变 M001 rev 0。

## 3. 矩阵尺寸、坐标与容量

### 3.1 合法 G 值

当前实现仅接受：

~~~text
G ∈ {64, 96, 128, 192}
N = G + 8
~~~

G 是内部矩阵边长；N 是包含四格白色 quiet zone 的完整符号边长。坐标从 0 开始，先行后列，记为 (row, column)。内部矩阵左上角在完整符号中的偏移为 (4,4)。

### 3.2 容量定义

令：

- 数据区单元数：D = (G - 16)^2。
- 每个 RS codeword 占 255 bytes = 2040 bits。
- RS 块数：J = floor(D / 2040)。
- 编码字节总数：S = 255J。
- 每个 RS 块承载 223 bytes。
- 每个 payload 的 SHA-256 摘要占 32 bytes。

因此：

~~~text
max_payload_bytes = 223J - 32
unused_data_cells = D - 2040J
~~~

| G | N | 数据单元 D | RS 块 J | 编码字节 S | 最大 payload | 未使用数据单元 | Header slots |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 64 | 72 | 2,304 | 1 | 255 | 191 B | 264 | 1,392 |
| 96 | 104 | 6,400 | 3 | 765 | 637 B | 280 | 2,320 |
| 128 | 136 | 12,544 | 6 | 1,530 | 1,306 B | 304 | 3,248 |
| 192 | 200 | 30,976 | 15 | 3,825 | 3,313 B | 376 | 5,104 |

3313 bytes 是当前最大 G=192 的 M001 原始 payload 上限，不是所有数据保护模式或未来容器的用户数据上限。若未来增加加密封装、文件名或其他元数据，必须从载体容量中扣除实际开销。

### 3.3 Header slot 数量

Header 位于内部矩阵外围 ring。按当前布局：

~~~text
header_slots = 29G - 464
~~~

该计数已扣除四个 marker 周围的 clipped 8×8 保留区域，以及 timing/calibration 单元。Header 只使用按行优先排序的前 336 个 slot；其余 header slots 在编码时保持白色。

## 4. 固定图案与矩阵布局

### 4.1 初始状态与黑白含义

- 初始化所有内部矩阵单元为白色。
- bit 0 表示黑色。
- bit 1 表示白色。
- 完整符号四周各增加 4 行/列白色 quiet zone。
- 矩阵序列化时每行是 ASCII 字符 0 或 1。

### 4.2 四角定位 marker

四个 7×7 marker 的左上角坐标为：

~~~text
(0,0), (0,G-7), (G-7,0), (G-7,G-7)
~~~

每个 marker：

- 最外圈 7×7 边框为黑色。
- 内部 5×5 区域为白色，但中央 3×3 区域为黑色。
- 右下 marker 的中央单元 (相对坐标 3,3) 特别设为白色，用于破除部分方向对称性。

每个 marker 周围再保留一个单元宽的白色分隔区；区域按矩阵边界裁切，实际保留区域为角落处的 8×8。

### 4.3 Timing 与 calibration

对每个整数 i，满足 8 ≤ i < G-8：

- timing row：单元 (7,i)。
- timing column：单元 (i,7)。
- calibration row：单元 (G-8,i)。

三个位置均写入：

~~~text
bit = (i - 8) mod 2
~~~

即从 i=8 的黑色单元开始黑白交替。它们属于固定图案，不属于数据区或 Header slots。

### 4.4 数据区

数据区为：

~~~text
rows    = 8 .. G-9
columns = 8 .. G-9
~~~

共 (G-16)² 个单元，按 row-major 顺序填充。只写入前 S×8 个数据 bit；剩余数据单元在编码时保持白色。

### 4.5 Header slots

Header slots 是内部矩阵 ring 中所有未被 marker、marker separator、timing 或 calibration 占用的单元，按 row-major 顺序排列。

- 前 112 个 slots：Header 副本 1。
- 接下来的 112 个 slots：Header 副本 2。
- 再接下来的 112 个 slots：Header 副本 3。
- 其余 slots：编码时保持白色。

## 5. H0 Header 二进制结构

### 5.1 固定长度

H0 长度为 14 bytes，即 112 bits。多字节整数使用 big-endian。Header bitstream 使用 MSB-first。

| Byte offset | Width | 字段 | 当前合法值/解释 |
|---:|---:|---|---|
| 0 | 2 | magic | 0x5644，即 ASCII “VD” |
| 2 | 1 | layout revision | 0 |
| 3 | 1 | method ID | 1 |
| 4 | 2 | G | 64、96、128 或 192 |
| 6 | 1 | alphabet bits | 1 |
| 7 | 1 | ECC profile | 1 或 3 |
| 8 | 4 | payload length | 无符号 32-bit，big-endian |
| 12 | 2 | header CRC | CRC-16/CCITT-FALSE，big-endian |

### 5.2 CRC-16

CRC 仅覆盖 Header 的前 12 bytes，即 offset 0 至 11。

参数：

- 名称：CRC-16/CCITT-FALSE。
- Polynomial：0x1021。
- Initial value：0xFFFF。
- RefIn：false。
- RefOut：false。
- XorOut：0x0000。
- 校验字符串 ASCII “123456789” 的结果：0x29B1。

CRC 用于检测偶然 Header 损坏，不提供发送者认证，也不抵御能够重算 CRC 的恶意修改。

### 5.3 三副本多数判决

112 个 Header bits 按原顺序连续重复三次，共 336 bits。解码时对每个 bit 的三个副本逐位多数判决：

- 至少两个已知副本为 0，判为 0。
- 至少两个已知副本为 1，判为 1。
- 若已知值不足以形成多数，拒绝 Header。

随后验证 CRC、magic、revision、method、G、alphabet bits、profile 和 payload length。不得仅凭 magic 推断格式。

## 6. Payload frame 与 SHA-256

令输入字节为 P，长度为 L：

~~~text
H = SHA256(P)                 # 32 bytes
F = P || H || zero_padding
len(F) = 223J bytes
~~~

约束：

~~~text
0 <= L <= 223J - 32
~~~

- 空 payload 合法。
- SHA-256 按原始 payload bytes 计算，不进行 UTF-8 解码、Unicode 规范化或换行转换。
- 零填充必须全部为 0x00。
- 解码后必须同时验证摘要和所有剩余填充字节为零。
- 摘要不匹配或填充非零均拒绝，不得输出部分 payload。

SHA-256 是无密钥摘要。攻击者可以修改 payload 并重新计算摘要，因此它不是恶意篡改认证、签名或身份凭据。

## 7. Reed–Solomon 编码

### 7.1 字段与生成多项式

- GF(256)。
- 多项式基底约简多项式：0x11D，即 x⁸+x⁴+x³+x²+1。
- primitive element：α=0x02，阶为 255。
- 加法：按位 XOR。
- 每块 RS(255,223)，32 parity bytes。
- 生成多项式：

~~~text
g(x) = product(i=0..31) (x + α^i)
~~~

GF(256) 中特征为 2，因此加法与减法相同。当前实现使用的 33 个生成多项式系数（高次到低次）为：

~~~text
01 74 40 34 AE 36 7E 10 C2 A2 21 21 9D B0 C5 E1
0C 3B 37 FD E4 94 2F B3 B9 18 8A FD 14 8E 37 AC 58
~~~

### 7.2 系统编码

每个 223-byte 数据块按最高次项在前解释为多项式：

1. 在数据块末尾追加 32 个 0 bytes。
2. 用 g(x) 做 GF(256) 多项式除法。
3. 将 32-byte 余数写入末尾。
4. 输出原始 223-byte 数据 + 32-byte parity，得到 255-byte codeword。

解码校验时，对每个 codeword 检查 α⁰ 至 α³¹ 对应的 32 个 syndrome。

### 7.3 交织

把 J 个 codewords 记为 C[i][k]，其中 i=0..J-1，k=0..254。

交织后的 stream 定义为：

~~~text
stream[k*J + i] = C[i][k]
~~~

即按 codeword 的 byte position 逐列读取，再在同一位置按块编号输出。总长度 S=255J bytes。

### 7.4 纠错边界

对每个 255-byte codeword，令：

- e = 错误 byte 数量。
- v = 已知擦除 byte 数量。

RS(255,223) 的保证纠错条件为：

~~~text
2e + v <= 32
~~~

这里的错误/擦除按 byte symbol 计数，不是像素数量、损坏面积百分比或 bit 数。当前图像读取器把一个 byte 的 8 个 bit 中只要出现至少一个未知采样，就把整个 byte 标记为 erasure。超过纠错半径时不保证成功或必然拒绝；必须继续通过 syndrome、SHA-256 和 padding 检查，且不得宣称超出边界仍可恢复。

## 8. ECC profiles 与数据区映射

### 8.1 Profile 1

Profile 1 使用恒等置换：

~~~text
a = 1
placed[(a*t) mod S] = stream[t]
~~~

即 placed 与 stream 相同。它仍然使用上述跨块交织。

### 8.2 Profile 3

Profile 3 在交织之后执行确定性的乘法置换：

1. 令 a 从 ceil(sqrt(S)) 开始向上递增。
2. 取第一个满足 gcd(a,S)=1 的整数。
3. 对每个 t=0..S-1：

~~~text
placed[(a*t) mod S] = stream[t]
~~~

逆向读取使用相同索引关系：

~~~text
stream[t] = placed[(a*t) mod S]
~~~

当前合法 G 对应的 profile 3 乘数：

| G | J | S | a |
|---:|---:|---:|---:|
| 64 | 1 | 255 | 16 |
| 96 | 3 | 765 | 28 |
| 128 | 6 | 1,530 | 41 |
| 192 | 15 | 3,825 | 62 |

这是零偏移的乘法置换，不应误写成带有非零平移量的通用 affine 变换。它是双射，不增加 parity、不改变容量，也不构成额外纠错能力。不得仅凭置换存在就声称 profile 3 比 profile 1 更抗干扰。

### 8.3 写入矩阵

将 placed 的每个 byte 按 bit 7 到 bit 0 展开为 MSB-first bits，依次写入第 4.4 节的数据区 row-major 单元。bit 0 写黑色，bit 1 写白色。剩余数据区单元保持白色。

## 9. 解码层级与当前实现边界

### 9.1 Matrix verifier 与 image reader 不是同一个能力

| 文件/模块 | 当前职责 | 重要限制 |
|---|---|---|
| [research/A0/verify.py](../research/A0/verify.py) | 确定性编码、矩阵构造、已知矩阵验证 | matrix verifier 不执行 RS 错误/擦除纠正；要求二进制矩阵 |
| [research/A0/check.py](../research/A0/check.py) | GF(256) RS 编码/错误与擦除纠正参考程序 | 纠错算法单元，不是完整图像定位器 |
| [research/A0/experiment.py](../research/A0/experiment.py) | 固定边界图像采样、结构检查、Header、擦除传播、RS 纠错、摘要与 padding 验证 | 仅支持已知完整裁切区域和四种直角方向；不做任意场景定位或透视矫正 |
| [decoder.py](../decoder.py) | PNG/光栅读取入口并调用 image reader | 文件/像素上限属于应用实现限制，不属于 M001 矩阵字段 |
| [make_vdcode.py](../make_vdcode.py) | 选择 G、生成 profile 3 矩阵并绘制 PNG 卡片 | PNG 外围文字与版式不是 M001 |

### 9.2 当前图像采样规则

A1.1 参考读取器当前行为：

- 输入为完整、紧密裁切且包含 quiet zone 的灰度符号。
- 枚举 G=64、96、128、192。
- 对每个 G 尝试四种 90° 旋转方向。
- 对每个单元取中央 50% 区域的像素中位数。
- 中位数小于 96 判黑色 0；大于 159 判白色 1；其余判未知 erasure -1。
- 校验 quiet zone、marker、separator、timing 和 calibration 固定单元。
- Header 三副本多数判决；数据 bit 的未知状态按 8-bit byte 聚合为 byte erasure。
- 逆置换、逆交织、RS 纠错、SHA-256 和零 padding 检查全部成功后才返回 payload。
- 只有恰好一个 G/方向候选成功时才接受，否则拒绝为不唯一或不可读。
- 当前 A1.1 读取器不检查未使用的 Header slots 和未使用的数据区单元是否仍为白色；编码器会将这些单元写为白色。

这不是任意背景中的 finder、任意角度旋转或透视校正。打印、相机、屏幕翻拍和真实环境恢复能力不能由该已知边界读取器推断。

### 9.3 当前 PNG card wrapper（非 M001）

当前 make_vdcode.py 选择能够容纳 payload 的最小 G，生成 profile 3 矩阵，以每单元 8×8 像素渲染，并把正方形符号放进纵向 4:5 卡片画布；卡片另有标题、版本文字、仓库地址和解码说明。decoder.py 的应用层读取器可尝试识别该纵向画布并裁出中央符号。

该卡片外框、标题文字、像素倍率、PNG 压缩方式和裁切规则均属于应用/展示层，不属于 M001 matrix wire contract。其他客户端可以用不同 PNG 尺寸和外围 UI，只要矩阵单元值与 M001 兼容。

当前 P0 候选 [PR #116](https://github.com/114qq/VisualData/pull/116) 的 bridge 将 3313 bytes 作为当前单卡最大输入，Create 后会调用读取器回读并逐字节比较，再发布 PNG。这是该应用候选的工作流验收，不是新的 M001 字段，也不代表 PR 已合并。

## 10. 确定性测试向量

权威输入与摘要表位于：

- [research/A0/vectors.json](../research/A0/vectors.json)
- [research/A0/full-vectors.json](../research/A0/full-vectors.json)

矩阵规范序列化为 ASCII 0/1，每行一行，行尾 LF，最后一行也有 LF，无 BOM。矩阵 SHA-256 对该规范化文本计算，不是 PNG 文件字节哈希。

当前 compact vectors.json 中的三个固定向量摘要：

| G | Profile | Payload | Header hex | a | Header slots | Frame SHA-256 | First parity hex | Matrix SHA-256 |
|---:|---:|---:|---|---:|---:|---|---|---|
| 64 | 1 | empty | 564400010040010100000000a97b | 1 | 1392 | fb03cc68a5c36b0da397b3f27df385ce0b8a241811086184f0a01f77b91f62a9 | a560d801fc2027f34dd38262ece2f6f272fae07a913c0975efd821f9283a8128 | 4bd40e4571677f702f095e9489ebe24951f655579ed9090117b27f0576248a2c |
| 64 | 1 | “VisualData” (10 bytes) | 56440001004001010000000a0831 | 1 | 1392 | b1ab093ae8fcef96df35f82a4716bb88ae8d05d40163a10fb0ce89d2e6cf6059 | a14741c3a328b25c7839789c50951a8e62ee9ee279e76919cf76ba02d7eb17c0 | 3db619957a030194f00cd8b69dee4150b94e5be0a8f639a1d1426d4bc8efce6a |
| 96 | 3 | “VisualData” (10 bytes) | 56440001006001030000000a2244 | 28 | 2320 | b84e9099811ba82344cd0af79b45c885428bca8383e6cb4fba6812202dc2055f | a14741c3a328b25c7839789c50951a8e62ee9ee279e76919cf76ba02d7eb17c0 | e5420e8823e3b2e49ecca0d25b937ef6e6a4d9478020ed800035ed215a7604a4 |

以上是参考实现生成并提交的测试摘要。full-vectors.json 的说明记录为从 compact fixtures 重建并核对阶段摘要；不能把它称为已完成的独立全量编码/解码互操作验证。

## 11. 现有实验记录与证据等级

| 记录 | 已报告结果 | 正确解释 |
|---|---|---|
| A0.1 / results.md | Python 3.13.5；GF 乘法、逆元、alpha cycle、CRC、24 个已知矩阵往返和若干拒绝用例 | 本地确定性参考计算记录，不是独立完整实现 |
| A0.2 | 对 GF 乘法和 RS 编码做独立 log/antilog 实现核对；r=16/32/64 的 224 组范围内纠错记录均精确恢复；3 个超界样例拒绝；2 个摘要/padding 负例拒绝 | RS 数学/单元级交叉核对，不是独立 M001 完整编码器/解码器；r=32 才对应 M001 |
| A1.1 | 24/24 clean matrices；32/36 已知边界数字图像用例 exact；6 个 RS 边界组合通过、2 个超界组合拒绝 | 局部数字图像实验；不代表统计可靠率、任意场景能力或物理信道能力 |

A1.1 的 36 个图像用例包括 clean、90/180/270 度旋转、2/3/4 pixels-per-module resize、Gaussian blur、JPEG 重编码及局部遮挡。已报告 blur sigma 4 和 8 两类失败；其余列出的用例通过。实验使用已知边界和固定裁切条件，不能据此宣称相机扫描、透视或打印恢复通过。

## 12. 安全与可靠性声明边界

M001 rev 0 本身：

- 不加密 payload。
- 不隐藏内容。
- 不验证发送者身份。
- 不防止攻击者修改 payload 后重新计算 SHA-256。
- Header CRC 不具备认证能力。
- RS 是纠错机制，不是加密或认证机制。
- 精确恢复声明只适用于通过完整解码、RS、SHA-256 和 padding 检查的输出。
- 超出 RS 纠错边界时不作恢复保证。
- 读取失败必须明确失败，不得输出部分或未经验证的 payload。

任何未来加密必须在独立 Envelope 规范中定义；不能把现有 SHA-256 描述为加密、签名或恶意篡改防护。

## 13. 兼容性验收清单

任何新的语言或客户端实现，在声称兼容 M001 rev 0 前至少需要：

1. 通过全部四个 G 值与 profile 1/3 的参数、容量和置换双射检查。
2. 逐字段生成正确的 14-byte H0 Header，并匹配现有 Header golden vectors。
3. 通过 CRC-16/CCITT-FALSE 标准校验串和固定 Header vectors。
4. 通过 GF(256) 乘法、alpha 阶、生成多项式和 parity vectors。
5. 对每个 G/profile 覆盖 payload 长度 0、1、max-1、max；超限必须拒绝。
6. 对齐 frame、每个 RS codeword、interleaved stream、placed bytes、bit order、matrix rows 和 canonical matrix SHA-256。
7. 验证单 Header 副本损坏的多数判决，以及 Header CRC、magic、revision、method、G、profile、length 的拒绝行为。
8. 验证错误 byte、已知 erasure 及 2e+v=32 边界；超出边界不作保证，并验证摘要/padding 失败时不释放 payload。
9. 对所有合法 payload bytes 做 exact-byte 回环，不进行文本解码、BOM 删除、换行转换或 Unicode 规范化。
10. 至少由第二个独立实现从输入 payload 自行生成矩阵并与 golden vectors 比对；不能读取预期输出作为输入，也不能只复用同一套编码函数。
11. 若声称支持图像读取，还必须单独验证 image sampler、固定图案、方向、擦除传播、资源限制和失败关闭行为。
12. 打印/相机/微信真机等物理信道必须另做预注册实验，不能用数字图像合成用例替代。

推荐参考命令（按各自依赖环境执行）：

~~~bash
python research/A0/verify.py
python research/A0/check.py
python research/A0/experiment.py
python test_decoder.py
python specification/check_m001_arithmetic.py
~~~

本规范提交时只执行了最后一项独立算术核查；其余结果均按已有研究记录标注，不声称在本次 PR 中重新运行。

## 14. 本轮源码追溯与未解决事项

### 14.1 与早期候选文档的差异

早期 methods/M001 候选文档曾把 H0 method ID 写成 1 或 2，并主要描述 profile 1；当前 A0.1 参考实现与读取器实际只接受 method ID 1、ECC profile 1 或 3。profile 3 是当前实现支持的置换配置，不是新 method ID。此处按锁定源码描述兼容性，不把早期候选文档中的 method ID 2 视为已分配或已实现。

### 14.2 本规范锁定的主要源码 blob：

| 路径 | Blob SHA-1 | 用途 |
|---|---|---|
| [methods/M001-binary-spatial-matrix.md](../methods/M001-binary-spatial-matrix.md) | d4e003f847c4b0a6ebcdaa74b95919e1c96c7d42 | 早期候选设计，非最终规范 |
| [research/A0/README.md](../research/A0/README.md) | 91124afb03a0a7cf60408af7e7b36dafb761cd86 | A0.1 布局、字段、容量和边界说明 |
| [research/A0/verify.py](../research/A0/verify.py) | 86c58efef2c9ed7addc14bf4b82b759b33b890ae | 确定性编码和 matrix verifier |
| [research/A0/check.py](../research/A0/check.py) | cfb42d0dfff27b3e029b3a672798510c7e8a9fb2 | RS 错误/擦除纠错 |
| [research/A0/experiment.py](../research/A0/experiment.py) | e1c37c394256c5973c6d2adccbb4b9280fb19b6a | 已知边界图像读取 |
| [research/A0/vectors.json](../research/A0/vectors.json) | d5fe27b0d9e58d7a67d85a54443dd66722e19ba5 | compact golden vectors |
| [research/A0/full-vectors.json](../research/A0/full-vectors.json) | 68d259ca2b2c3e7d31aab9f6b5f57fcfadf453b6 | 重建的完整参考 fixtures |
| decoder.py (main baseline) | 75fc95f59b24900c0694351d8886291e93e9b611 | 图像/PNG 读取入口 |
| [make_vdcode.py](../make_vdcode.py) | b5c97742bfbee0d76a6844e52903682dc460ce8c | profile 3 PNG 卡片生成 |
| [test_decoder.py](../test_decoder.py) | 78f994bdc79d62d7cf9ac27fa6690d362a513ea4 | 图像往返测试 |

当前 P0 候选 [PR #116](https://github.com/114qq/VisualData/pull/116) head 为 33f3fb9a4d0101f2967e216c4135500b46ddba51。该 head 中 research/A0/verify.py、check.py、experiment.py 和 make_vdcode.py 的 blob 与 main 基线相同；decoder.py 有图像采样实现调整，但其引用的 M001 matrix/ECC 算法文件保持相同。PR #116 的 bridge 仍属于未合并应用候选，不是新的 M001 格式定义。

仍未完成：

- 第二套真正独立的完整矩阵编码器与解码器。
- 所有 G/profile/长度边界的跨语言互操作向量。
- 独立 decoder 对完整 Header、固定图案、RS correction 和 erasure propagation 的端到端复现。
- 任意场景定位、透视矫正和真实相机/打印物理实验。
- 由维护者和项目负责人审阅并批准本规范成为正式规范。

**结论：** 本文件把当前实现中可追溯的 M001 rev 0 行为整理为兼容性草案。它降低后续跨语言移植时的猜测空间，但在独立互操作与负责人批准前，仍应保持 DRAFT，不应标记为已冻结标准。
