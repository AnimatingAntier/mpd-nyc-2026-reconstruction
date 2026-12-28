# NYC 26 · 三维临摹与制作流程

**50 个 Blender 工程**　·　48 个正片镜头　·　1,677 帧动画参数　·　4 组可直接合成的 4K 样例

[提示词目录 · 27 条](docs/PROMPTS.md#提示词目录) · [完整制作对话](docs/DIALOGUE.md) · [分层图集](docs/BREAKDOWN.md) · [重建教程](docs/BUILD.md)

<details>
<summary><strong>展开 27 条提示词，直接跳到对应对话</strong></summary>

| 阶段 | 选择一条，跳到原话和后续回复 |
|---|---|
| 最初委托 | [01 整片临摹与片头声明](docs/DIALOGUE.md#创作者-001) · [02 询问首版做法](docs/DIALOGUE.md#创作者-024) |
| 重建与交付 | [03 改成可编辑三维重建](docs/DIALOGUE.md#创作者-028) · [04 只交付一个 4K 版](docs/DIALOGUE.md#创作者-031) · [05 全程静音](docs/DIALOGUE.md#创作者-036) · [06 询问精修进度](docs/DIALOGUE.md#创作者-152) |
| 第 3 镜 | [07 悬桥钢架](docs/DIALOGUE.md#创作者-217) |
| 第 22–28 镜 | [08 鱼眼透视与车阵旋转](docs/DIALOGUE.md#创作者-283) · [09 两次突然放大](docs/DIALOGUE.md#创作者-286) · [10 破案了](docs/DIALOGUE.md#创作者-287) · [11 暂停车阵修订](docs/DIALOGUE.md#创作者-307) · [12 继续第 24 至 28 镜](docs/DIALOGUE.md#创作者-310) |
| 第 33–37 镜 | [13 灯阵生长与路牌流动纹理](docs/DIALOGUE.md#创作者-377) |
| 第 5、46 镜 | [14 闪烁辅助线与回拉速度](docs/DIALOGUE.md#创作者-502) · [15 以原片为准](docs/DIALOGUE.md#创作者-511) |
| 第 46–48 镜 | [16 连看三个镜头](docs/DIALOGUE.md#创作者-574) · [17 重影收起](docs/DIALOGUE.md#创作者-577) · [18 追问重影特效](docs/DIALOGUE.md#创作者-580) |
| 雕像与片头 | [19 信号灯与雕像等三处调整](docs/DIALOGUE.md#创作者-583) · [20 继续雕像与信号灯](docs/DIALOGUE.md#创作者-615) · [21 手臂粗细](docs/DIALOGUE.md#创作者-620) · [22 暂停雕像精修](docs/DIALOGUE.md#创作者-651) · [23 继续第 45 镜与片头](docs/DIALOGUE.md#创作者-653) |
| 流程长片 | [24 同步对比与分层演示](docs/DIALOGUE.md#创作者-769) · [25 确认创作署名](docs/DIALOGUE.md#创作者-772) · [26 黑幕排版](docs/DIALOGUE.md#创作者-774) · [27 工具 Logo](docs/DIALOGUE.md#创作者-776) |

</details>

![自行车阵的最终合成画面](三维重建/review/28_0947.jpg)

这是对 Motion Plus Design NYC 2026 预告片的非官方临摹研究。镜头中的钢架、自行车、交通灯、路牌、雕像和机械标题都可以在 Blender 里拆开编辑。Python 脚本负责场景生成、动画、投影和合成，GLSL 着色器处理体积光和蒸汽。

An unofficial study of the Motion Plus Design NYC 2026 trailer. Open any of the 50 Blender files directly, or composite one of the four included 4K examples. The original trailer and soundtrack are not distributed.

[镜头清单](三维重建/studio/shots.csv) · [授权与署名](NOTICE.md)

## 先看一个镜头

| 第 03 镜 · 悬桥钢架 | 第 28 镜 · 自行车阵 |
|---|---|
| [![桥塔灰模](三维重建/review/model/03_0126.jpg)](三维重建/scenes/03.blend) | [![自行车阵灰模](三维重建/review/model/28_0947.jpg)](三维重建/scenes/28.blend) |
| 第 37 镜 · 动态路牌 | 第 45 镜 · 自由女神 |
| [![路牌](三维重建/review/37_1212.jpg)](三维重建/scenes/37.blend) | [![自由女神](三维重建/review/45_1541.jpg)](三维重建/scenes/45.blend) |

下载后直接打开根目录的 **[制作流程与镜头索引.html](制作流程与镜头索引.html)**，可离线浏览 257 张合成样帧。拖动滑杆比较灰模与最终画面，点击任意镜号查看场景、脚本和合成参数。页面不播放声音。

只想改模型时，用 Blender 5.1 打开 [01 至 48 镜](三维重建/scenes)。片头的 [机械灯盘](三维重建/opening/01_Bell_Array.blend) 和 [立体字模](三维重建/opening/02_Letterpress.blend) 各有一份独立工程。

## 在干净环境中合成 4K 静帧

在 Windows x64、Python 3.13 下验证。先在仓库根目录安装依赖。四个样例附有渲染通道，合成这些样帧无需先运行 Blender。部分体积效果需要 OpenGL 4.3。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r .\三维重建\requirements.txt
.\三维重建\nyc.cmd doctor
.\三维重建\nyc.cmd frame 45 31 --out liberty.png
```

| 镜头 | 镜内帧，从 1 起 | 参考时间线，从 0 起 | 输出命令 |
|---|---:|---:|---|
| 悬桥钢架 | 16 | F0126 | `nyc.cmd frame 03 16 --out bridge.png` |
| 自行车阵 | 29 | F0947 | `nyc.cmd frame 28 29 --out bicycles.png` |
| 动态路牌 | 27 | F1212 | `nyc.cmd frame 37 27 --out signs.png` |
| 自由女神 | 31 | F1541 | `nyc.cmd frame 45 31 --out liberty.png` |

表格中的命令在 `三维重建` 目录下运行，PowerShell 用户请在 `nyc.cmd` 前加 `.\`。运行 `.\三维重建\nyc.cmd panel` 打开调整台。未烘焙的帧会先显示邻近样帧，重新渲染后才会反映参数变化。

## 从源码找到设计细节

- [悬桥钢构](三维重建/studio/span_metal.py) 和 [缆索](三维重建/studio/span_cables.py) 分别控制桥身构件与吊杆。
- [鱼眼车阵](三维重建/studio/cycle_lens.py) 可检查旋转、超广角投影与两次跳跃放大。
- [路牌网点](三维重建/studio/tower_optics.py) 使用几何表面输出的 Grid、Press、Fleck 通道。
- [火炬手臂](三维重建/studio/liberty_arm.py) 和 [冠冕](三维重建/studio/liberty_crown.py) 独立建模。
- [片名余像](三维重建/studio/rack_after.py) 与 [曝光](三维重建/studio/rack_exposure.py) 负责回拉时的叠影和收束。
- [长片工具](流程长片制作/scripts) 处理黑底署名、逐帧对比、分层演示、声音和章节封装。

## 署名与使用范围

项目维护者为 [AnimatingAntier](https://github.com/AnimatingAntier)，片内创作署名为 Astra6.3。参考视频由 @多罗的笔记 发布，见 [【动态设计样片】Motion Plus Design NYC trailer 2026 MPD 预告片](https://www.bilibili.com/video/BV1vAhb6QEcV?spm_id_from=333.1245.0.0)。本项目与原作制作方没有官方关联。

本项目代码使用 [MIT](LICENSE)。可授权的原创模型与美术使用 [CC BY 4.0](LICENSES/CC-BY-4.0.txt)。字体、第三方标志、原作及其音乐等各自保留原有权利，详见 [NOTICE.md](NOTICE.md)。原片、原声、对比视频、完整版成片和大批量渲染缓存均留在本地。运行同步对比须自行提供有权使用的参考视频。
