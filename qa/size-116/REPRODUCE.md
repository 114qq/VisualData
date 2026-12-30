# #105 · 复核和重跑

## 输入与边界

所有分包与传输结果来自本地 Windows 10 x64 19045，PowerShell 7.7，CPython 3.10.11，zlib 1.2.13，Node 20.15.1，自带 [Brotli](https://nodejs.org/api/zlib.html) 1.1.0，Playwright 1.66.1，Chrome 159.0.8154.113、Firefox 162.0.1、WebKit 27.2。结果来源见 [manifest.json](manifest.json)。

原始 #116 的工作流记录为 [52667879194](https://github.com/114qq/VisualData/actions/runs/52667879194)、[52667879160](https://github.com/114qq/VisualData/actions/runs/52667879160)、[52667879199](https://github.com/114qq/VisualData/actions/runs/52667879199)、[52667879126](https://github.com/114qq/VisualData/actions/runs/52667879126)、[52667879233](https://github.com/114qq/VisualData/actions/runs/52667879233)。这些编号仅说明原输入的来源。此次本机重新封装和测试没有 Actions 运行编号。

从第一个运行取三份输入。以 [下载校验表](https://github.com/114qq/VisualData/blob/338d0590ee00adf8d33f5962a4e0e6e79d78e6f4/reviews/105-windows-preview/inputs.json) 中的 116 组核对实际 ZIP。使用新建、路径较短的本地试验目录，不覆盖用户文件。

| 本地文件 | Artifact | 用途 |
|---|---:|---|
| all-owner.zip | 18205474466 | [原包](README.md)，唯一分包源 |
| windows.zip | 18206867052 | 验证原指南中的 Windows 下载 |
| web.zip | 18206855841 | 验证原指南中的 Web 下载 |

## 只核对已提交的数据

在本目录中使用 Python 3.10.11 运行下列命令。前者核对分组、12 份浏览器记录和传输一致性。后者对临时副本施加六项反向控制。均不启动产品。

~~~powershell
python -B verify.py
python -B test_evidence.py
~~~

## 从归档复现

只在信任的本机环境执行已审查的二进制与源码。用独立、干净的 [原版源码](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/browser_test.py) 工作树运行现有测试。输入和输出目录分开。以下为 PowerShell 命令，环境变量指向上述本机路径。冒烟和浏览器两组命令独立执行。每次重跑选新输出目录，保留失败结果。

~~~powershell
$ErrorActionPreference = 'Stop'
$sizeDir = (Get-Location).Path
$combinedDir = $env:VDCODE_SOURCE_116
$allBuild = $env:VDCODE_INPUT_116
$testbase = $env:VDCODE_NEW_OUTPUT
$py = $env:VDCODE_PYTHON
$t = $env:VDCODE_WEB_RELEASE_TEMPLATE
$sourceAll = '33f3fb9a4d0101f2967e216c4135500b46ddba51'
$split = "$testbase/split"
$env:OPENBLAS_NUM_THREADS = '1'
$env:PYTHONUTF8 = '1'
New-Item -ItemType Directory $testbase -ErrorAction Stop
Set-Location -LiteralPath $combinedDir
if ((git rev-parse HEAD) -ne $sourceAll -or (git status --porcelain)) { throw 'Source' }
& $py -B "$sizeDir/split.py" "$allBuild/all-owner.zip" $split
if ($LASTEXITCODE) { throw 'ZIP' }
& $py -B "$sizeDir/verify.py" $split $t
if ($LASTEXITCODE) { throw 'Snapshot' }
& $py -B "$sizeDir/transfer.py" "$split/web/Web" $combinedDir "$testbase/network2"
if ($LASTEXITCODE) { throw 'Transfer' }
~~~

模板路径指向 Godot 4.6.3.stable 的 web_nothreads_release.zip。固定 Python 与 zlib 以比较 ZIP 字节和压缩级别。[verify.py](verify.py) 的两项可选参数另外核对本机候选 ZIP 和 release 模板，报告部分始终读取仓库内的固定证据。新浏览器结果请单独与 evidence/network2 和以下两组输出对照。浏览器版本、冷启动计时和请求顺序可能不同。

### 两组本机命令

在上面的变量仍有效且当前目录为 #116 源码时运行。[原版驱动](https://github.com/114qq/VisualData/blob/33f3fb9a4d0101f2967e216c4135500b46ddba51/web/browser_test.py) 需要配置其 Python 依赖、已安装 Chrome 和匹配的 Playwright Firefox、WebKit。Chrome 使用本机通道。使用独立的临时用户数据、浏览器缓存和测试输出。Windows 控制台导出与编码器来自本次各自的解压目录。

~~~powershell
if((git rev-parse HEAD) -ne $sourceAll){throw 'Source'}
$failed=0
foreach($variant in @('paired','owner')){
 $web,$desk=if($variant -eq 'paired'){'web';'windows'}else{'owner';'owner'}
 $exe="$split/$desk/Windows/codec/vdcode-codec.exe"
 $site="$split/$web"
 $logs=New-Item -ItemType Directory "$testbase/core-$variant"
 & "$split/$desk/Windows/VDCodePrompt.console.exe" --headless --quit-after 8 *> "$logs/start.log"
 $rc=$LASTEXITCODE; "startup $variant exit=$rc" |Tee-Object -FilePath "$logs/run.txt"; if($rc){$failed=1}
 $jobs=[ordered]@{
  launcher=@('ci/preview/check_launcher.py',$site)
  bridge=@('test_codec_bridge.py','--codec-exe',$exe)
  cli=@('test_packaged_codec.py','--exe',$exe)
  guide=@('launch/check.py',"$site/Guide","$logs/guide-check",'chromium','--chrome')
  sample=@('launch/verify_preview.py','--source','.', '--windows',"$allBuild/windows.zip",'--web',"$allBuild/web.zip",'--codec',$exe,'--output',"$logs/sample-check",'--manifest',"$site/Guide/builds.json")
 }
 foreach($entry in $jobs.GetEnumerator()){
  $myargs=$entry.Value;$n=$entry.Key
  & $py -B @myargs *> "$logs/$n.log"
  $rc=$LASTEXITCODE;"$n $variant exit=$rc"|Tee-Object -FilePath "$logs/run.txt" -Append;if($rc){$failed=1;Get-Content "$logs/$n.log" -Tail 5}
 }
}
if ($failed) { throw 'Core' }
~~~

~~~powershell
if ((git rev-parse HEAD) -ne $sourceAll){throw 'Unexpected driver'}
for($i=0;$i -lt 50 -and !(Test-Path "$split/summary.json");$i++){Start-Sleep -Seconds 2}
if(!(Test-Path "$split/summary.json")){throw 'Missing verification'}
$failed=0
foreach($variant in @('paired','owner')){
 $web,$desk=if($variant -eq 'paired'){'web';'windows'}else{'owner';'owner'}
 $exe="$split/$desk/Windows/codec/vdcode-codec.exe"
 if((Get-FileHash $exe).Hash -ne 'ea6f2dd6f394a5871139a5bf8b141bc7ae5fa55b3931532542412f7e2270d20b'){throw 'Unexpected codec'}
 $logs=New-Item -ItemType Directory "$testbase/results-$variant"
 foreach($engine in @('chromium','firefox','webkit')){
   $extra=@();if($engine -eq 'chromium'){$extra+=@('--chrome')}
   & $py -B web/browser_test.py "$split/$web/Web" "$logs/web" $engine --codec $exe @extra *> "$logs/$engine.log"
   $rc=$LASTEXITCODE
   "browser $variant $engine exit=$rc"| Tee-Object -FilePath "$logs/run.txt" -Append
   if($rc){$failed=1;Get-Content "$logs/$engine.log" -Tail 3}
 }
}
if ($failed) { throw 'Browser' }
~~~

## 记录的处理

每个引擎的 result.json 在 evidence 下按视口命名。日志按 UTF-8、LF、去除行尾空白保存。保留 [本地原始日志字节数与摘要](evidence/original-logs.json)。network1 为首次观测，network2 增加了 worker 计数与独立直接请求。原始观察未被覆盖。没有提交任何 ZIP、运行库、截图或用户数据。
