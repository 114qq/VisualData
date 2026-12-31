# #105 · Windows 本地占用与组件加载

**先保留所有依赖。** 两份测试目录的逻辑内容相同。使用 NTFS 压缩的副本少分配约 97.66 MB，六轮交替测试未观察到明显的热运行速度优势。另发现超限拒绝会加载图像库，建议在单独代码分支先检查输入。未更改安装方式、系统设置、用户安装目录、原试用包或代码算法。

## 文件占用

在 Windows 10 19045 的同一 NTFS 卷上，复用 [#121](../size-116/README.md) 和 [#127](../package-105/README.md) 对同一独立 Windows ZIP 的测试提取目录。后者在上一轮结束后只对至少 1 MiB 的 13 个实验副本文件使用系统 [compact /C](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/compact)。压缩测试目录不是候选安装器。使用前后对照各目录的 1,324 个相对路径、文件摘要和选定 Windows 标志。13 项压缩属性另行核对。没有修改下载包。

| 字节 | 普通目录 | NTFS 测试副本 |
|---|---:|---:|
| 逻辑文件长度合计 | 279,176,512 | 279,176,512 |
| 按文件累加 AllocationSize | 281,307,672 | 183,646,744 |
| 其中 VDCodePrompt.exe | 104,660,992 | 60,805,120 |
| 其中 cv2.pyd | 90,038,272 | 54,910,976 |
| 其中 OpenBLAS DLL | 20,418,560 | 12,775,424 |

[逐文件对照](evidence/storage.json) · [执行结果](evidence/storage.txt)。上述分配量用 [FILE_STANDARD_INFO](https://learn.microsoft.com/en-us/windows/win32/api/winbase/ns-winbase-file_standard_info) 读取，差额 97,660,928 字节，占普通副本的 34.72%。其中三项占差额 86,626,304 字节。未纳入目录、元数据、快照、临时文件或安装时峰值，不能当作整卷可用空间变化。辅助字段 ntfs_reported 来自 [GetCompressedFileSizeW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-getcompressedfilesizew)，未压缩文件可能返回逻辑大小，该列不可替代 AllocationSize。此前 68,252,314 字节是 7z 归档长度，两种收益不能相加。

## 程序启动、工作与拒绝

[bench.py](bench.py) 用相同的 7 字节合成样例和一个 3,314 字节拒绝样例。每组先单独观察一次模块映射。计时另开进程，交替顺序 AB、BA，重复三次，每种操作每个目录各六次。计时从创建进程之前到退出并读完响应，含启动开销。先前的校验已经读取过文件，未清空系统缓存。每行是本机中位值，单位毫秒。

| 操作 | 普通 | 压缩 |
|---|---:|---:|
| [Godot 无界面](https://docs.godotengine.org/en/stable/tutorials/editor/command_line_tutorial.html)启动并运行 8 帧后退出 | 388.50 | 384.30 |
| 生成并验证 | 514.85 | 509.95 |
| 解码 | 467.20 | 467.20 |
| 另存 PNG | 138.50 | 138.30 |
| 另存字节 | 137.10 | 137.05 |
| 编码超限拒绝 | 255.30 | 251.20 |

[全部记录及模块](evidence/timing.json) · [运行日志](evidence/timing.txt)。每轮检查解码、保存和 PNG 一致性，超限要求退出 1、仅有错误 JSON 且没有输出。启动数据不表示窗口首帧可用时间。样本很少，不能排除冷启动、慢盘、更新、杀毒软件和实际 UI 的额外成本。没有建议默认开启压缩。

[PyInstaller 的 collect_all](https://pyinstaller.org/en/stable/hooks.html) 用于 [#116 的打包规格](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/packaging/vdcode-codec.spec)。用 [psutil.memory_maps](https://psutil.readthedocs.io/stable/#psutil.Process.memory_maps) 只采样测试启动的直接子进程，仅保留包内相对文件名。两组均在编码、解码及拒绝超限输入时观察到 cv2.pyd 与 OpenBLAS，在无界面启动和两种另存中未采到。映射不等于实际调用了 BLAS 函数，采样也可能漏掉短暂加载。不能据此删除任何库。

## 复核与交接

从本目录运行 `python -B verify.py`，复核两种分配量差异、试次顺序、中位值、摘要、拒绝与[验收结果](evidence/run.txt)。[验证输出](evidence/verified.txt) · [原日志指纹](evidence/raw.json) · [清单](manifest.json)。

完整复跑需要已经过审核的两份隔离测试目录。PLAIN 和 NTFS 均包含 Windows 子目录，可参照 [#127 的提取步骤](../package-105/README.md) 从相同 ZIP 获取。仅在可丢弃的独立副本上选取 13 个至少 1 MiB 的文件，按名称分别使用系统 compact /C。不要压缩正在使用的安装目录。使用隔离的应用配置、临时目录和单线程 OpenBLAS 环境。本组脚本本身不设置压缩属性。

```powershell
python -B bench.py PLAIN NTFS NEW_OUTPUT
python -B storage.py PLAIN NTFS NEW_COUNTERS.json
python -B ../package-105/accept.py SOURCE_116 NTFS WEB GUIDE_INPUTS NEW_ACCEPTANCE
```

第三条命令沿用 #127 验收驱动与原 Web 分包。九条子命令通过，含 [Chrome](evidence/chromium.txt)、[Firefox](evidence/firefox.txt)、[WebKit](evidence/webkit.txt) 两种视口、停服重载、双向互读和 Windows 程序运行前后校验。浏览器警告保留。尚无真实手机、系统文件选择器、冷缓存或长期更新结论。建议 GPT 先复核磁盘计量，再评估独立的低空间选项是否值得维护。
