# 从工程到成片

[返回首页](../README.md) · [分层图集](BREAKDOWN.md) · [素材与许可](../NOTICE.md)

## 选择起点

- 只看镜头时，下载或克隆整个仓库，打开 [制作流程与镜头索引.html](../制作流程与镜头索引.html)。页面从本地读取相邻的目录，单独下载 HTML 无法加载图片。
- 修改几何、镜头或材质时，用 Blender 5.1 打开 [scenes](../三维重建/scenes) 或 [opening](../三维重建/opening) 下的工程。用副本保存实验版本。
- 只调整合成时，先试首页的四组样例。其余帧需要本地烘焙。制作长片还需要另备有权使用的参考视频。

## 环境与检查

以下 PowerShell 命令均在仓库根目录执行。制作环境为 Windows x64 和 Python 3.13。可视化调整台还需要 tkinter。体积效果需要支持 OpenGL 4.3 的驱动。Cycles 渲染优先使用 OptiX，常规烘焙在无法启用时使用 CPU。输出视频需要可编码 10 位 HEVC 的 FFmpeg，包含 libx265 与 AAC。

```powershell
python -m venv .venv
$py = '.\.venv\Scripts\python.exe'
$nyc = '.\三维重建\nyc.cmd'
& $py -m pip install -r .\三维重建\requirements.txt
& $nyc doctor
& $nyc checkfiles
& $nyc list
```

`doctor` 检查工程、参数及样例是否齐全。`checkfiles` 依据发布时的 SHA-256 清单比对文件，编辑后报告差异是正常现象。`list` 显示每个镜头的帧区间与脚本。Blender 和 FFmpeg 默认从 PATH 查找，也可以分别将 `$env:NYC_BLENDER`、`$env:NYC_FFMPEG` 设为相应可执行文件的完整路径。每次新开 PowerShell 都需重新设置上面的 `$py` 和 `$nyc`。

## 单镜头迭代

以第 03 镜为例。先从已有通道输出一帧，在 Blender 修改 `三维重建/scenes/03.blend` 后，重新烘焙同一帧并合成。

```powershell
& $nyc frame 03 16 --out bridge-before.png
# 在 Blender 保存场景修改后继续
& $nyc bake 03 16
& $nyc frame 03 16 --out bridge-after.png
```

镜内帧从 1 起算。第 03 镜起点为 F0111，第 16 帧是 F0126，加上片头的 96 帧后位于剪辑时间线第 222 帧。两条时间线都从 0 起算。详见 [shots.csv](../三维重建/studio/shots.csv)。

| 命令 | 用途 |
|---|---|
| `& $nyc panel` | 打开镜头调整台，编辑合成参数。缺少渲染通道时使用附近的预览图。 |
| `& $nyc bake 03 1 12` | 重新渲染镜内第 1 至 12 帧，含首尾。相同名称的渲染通道会更新。 |
| `& $nyc meta 03 16` | 只重取相机投影和控制参数。几何、灯光或遮挡变化仍需烘焙。 |
| `& $nyc audit` | 通过 Blender 重新读取所有工程并更新物体和关键帧清单。 |
| `& $nyc build 03` | 从建模脚本重建工程。先备份已有工程到 history，再写入新场景。手工编辑已有工程时请跳过此步。 |

[comps/motion](../三维重建/comps/motion) 中的压缩 JSON 保存 48 个镜头逐帧的参数。本地渲染目录生成新参数后，合成程序会优先使用它们。工程文件不包含整套渲染缓存。

## 全片重建

先生成烟雾模拟。第 07 至 09 镜共享一组模拟，第 39 和 40 镜也共享一组。接着渲染片头 00 和 48 个正片镜头。全量渲染和 10 位中间帧会占用数十 GB，建议先测试一个镜头。

```powershell
foreach ($s in '07','21','39','41','42','45') {
    & $nyc flow $s
    if ($LASTEXITCODE) { throw "模拟中断 $s" }
}
foreach ($i in 0..48) {
    & $nyc bake ('{0:D2}' -f $i)
    if ($LASTEXITCODE) { throw "烘焙中断 $i" }
}
```

首次制作时可合成片头音效，正片使用静音音轨。下列命令只写文件，不调用播放器。再次调整 [混音配置](../三维重建/audio/levels.json) 后，用 `& $nyc remix` 更新。

```powershell
& $py -B .\三维重建\studio\mixdown.py --synth --silent-body --apply
& $nyc fullcheck
```

如需导入已获授权的本地声轨，可将上面的 `--silent-body` 换成 `--import-body .\local\reference.mp4`。这会更新本地正片及衔接音轨。原片、音轨与第三方标志文件均未随仓库发布。缺少标志时署名使用文字。

仅需主片可直接运行 `& $nyc export`。若还要制作流程长片，改用下面两条命令，保留中间文件供逐层演示使用。准备中断时可在第一条末尾加 `--resume`。默认主片名为 `MPD_NYC_2026_Astra6.3_4K.mp4`，输出前请确认该路径空闲。

```powershell
$ten = '.\三维重建\delivery\QC_4K\ten'
& $py -B .\三维重建\studio\finish.py --prepare $ten
& $py -B .\三维重建\studio\finish.py --from-cache $ten --preset slow --crf 11
```

## 可选的同步对比与分层演示

[长片脚本](../流程长片制作/scripts/build_long.py) 读取主片、混音和 10 位缓存。同步对比另需本地提供对应版本的原视频，放在 `local/reference.mp4` 或通过 `$env:NYC_REFERENCE` 指定。制作时参考视频为 1920 × 1080、24 fps、1,935 帧。对比区段从参考片第 0 帧对齐到主片第 96 帧，共 1,677 帧。请使用有权使用的素材并保留时间基和首帧。长片的音画校验按有声版本设计，静音正片会影响音频相关性检查。

```powershell
& $py -m pip install av==19.1.0
& $py -B .\流程长片制作\scripts\build_long.py --output "NYC_完整流程_4K.mp4" --rebuild-models --cpu-check
```

请使用尚未占用的文件名。`--cpu-check` 让最终解码校验走 CPU。四段演示的镜号和时间范围见 [project_long.py](../流程长片制作/scripts/project_long.py)。仅查看演示阶段时可以直接浏览[分层图集](BREAKDOWN.md)，无需参考视频。
