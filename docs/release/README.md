# VDCode 预览版的发布前检查 · #105

**仅供内部验收。** 当前唯一试用输入为 [#116](https://github.com/114qq/VisualData/pull/116)。代码改进、压缩对比与本页的目标流程均未替换原包。#112 的 155 条分发审查路径全部保留 BLOCKED。本次无发布、托管、签名、自动更新、安装器或工作流权限变更。

[发布流程提案](PROCESS.md) · [安全反馈](../../SECURITY.md) · [本次执行清单](manifest.json) · [#122 分发选择](https://github.com/114qq/VisualData/blob/4fc03068fb66b5647cca7b5cc956e509f3762d32/docs/product/DISTRIBUTION-OPTIONS.md)

## 清单覆盖了什么

在 Windows 10 x64 下只读核对 [#116 原始 ZIP](https://github.com/114qq/VisualData/actions/runs/52667879194/artifacts/18205474466)，按 [#112 固定映射](https://github.com/114qq/VisualData/blob/556518ffd82f21d629372e6718c018cd820b8e4e/reviews/105-windows-preview/binary-map.csv) 生成了[文件级 CycloneDX 1.6 SBOM](evidence/owner-116.cdx.json)。标记为 `incomplete`。范围限于这张映射表，不推断包版本、传递依赖或许可证结论。

| 核对对象 | 结果 |
|---|---|
| 原包 | 源码 [33f3fb9a4d0101f2967e216c4135500b46ddba51](https://github.com/114qq/VisualData/commit/33f3fb9a4d0101f2967e216c4135500b46ddba51)，318,342,138 字节，SHA-256 `319c86f7696de0c695c8e9de9f388e8793f0b0b135a76b5c2f608b785addae6d` |
| 压缩包成员 | 1,384 项。逐项核对 SHA256SUMS 列出的 1,383 个文件，剩余一项为 SHA256SUMS 自身。另核对 SOURCES.json 的来源 |
| #112 跨包映射 | 155 行，SHA-256 `34bf21d950f64e790901906dc746e5d1ed39d229f5116f27c7961152584e1e4d`。#116 实际存在 14 组共 154 行，逐一匹配路径、摘要与分组 |
| 仅在 #106 的一行 | `Windows/codec/_internal/cv2/opencv_videoio_ffmpeg510_64.dll` 在 #116 缺席。保留 #112 的阻塞，不把该 DLL 写成 #116 组件 |
| 许可边界 | 命中、缺席和文件同名都不能确认授权。仍需供应商证据、版本归属、随附通知、源码义务与独立复核 |

上述 SHA-256 只检查与指定输入一致。原包的完整成员核对和 SBOM 的 154 条文件记录回答不同问题。没有执行包内程序，没有把这份部分清单当作软件依赖总表。后续若要分发，须对每个最终制品另建完整清单，含运行时、嵌入组件、实际版本、来源与依赖关系。

## 离线复核

在仓库根目录运行。生成器和测试仅需 Python 标准库，本次为 3.10.11。另用 jsonschema 4.26.0 和 PyYAML 6.0.3 做独立的静态检查。检出原始映射时保持字节不变，避免换行转换。使用 [CycloneDX JSON 参考](https://cyclonedx.org/docs/1.6/json/) 对应的 [1.6 官方模式](https://github.com/CycloneDX/specification/blob/1.6/schema/bom-1.6.schema.json)，Git blob `d52d4631b42c3c6370bc545e369611327ff6e1c8`。所有输入均从本地读取。命令中的文件名指向已独立取得的固定输入。

```powershell
python -B docs/release/test_inventory.py
python -B docs/release/inventory.py all-owner.zip binary-map.csv regenerated.cdx.json
Get-FileHash -Algorithm SHA256 -LiteralPath regenerated.cdx.json,docs/release/evidence/owner-116.cdx.json
python -B docs/release/check_evidence.py bom-1.6.schema.json binary-map.csv
```

- [原包生成记录](evidence/inventory-01.txt) 含预期输出摘要。输出必须使用新路径，避免覆盖原件。原包不可用时只能复核已存清单与映射，不能声称重验原包。
- [11 项合成测试](evidence/controls-01.txt) 覆盖错误压缩包、文件被修改、未声明文件、错误来源、缺席项处理、状态漂移、摘要不匹配、漏行、重复路径等。样例没有来自用户的数据。
- [静态检查](evidence/check-01.txt) 对照固定 JSON Schema、文件映射和组件引用，解析 [Bug 表单](../../.github/ISSUE_TEMPLATE/bug_report.yml) 与 [建议表单](../../.github/ISSUE_TEMPLATE/feature_request.yml)，检查脱敏提醒、字段标识与必选确认。依据 [GitHub 表单说明](https://docs.github.com/en/communities/using-templates-to-encourage-useful-issues-and-pull-requests/syntax-for-issue-forms) 编写，未在默认分支验证渲染或投递。

## 交接

建议 GPT 独立从 #112 指定提交取得原始 CSV，重算 #116 校验值，复核缺席行与未覆盖组件。请维护者确认私下报告渠道、渠道支持期和分发门槛。实际漏洞接收配置、可信构建证明、签名、生产回退与完整供应链审查均待办。
