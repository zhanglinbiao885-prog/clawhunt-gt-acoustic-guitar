# 原木民谣吉他静物 GT（Blender 原生工程）

ClawHunt 任务 23411 交付：器物/产品/静物 · 乐器 · 中等。

## 文件
- `acoustic_guitar_gt.blend` — 完整 Blender 工程（4.2 LTS）
- `build_guitar.py` — 原创程序化建模脚本，可完整重建该工程：
  `blender -b --python build_guitar.py`
- `verify_blend.py` — 重开工程核对结构：
  `blender -b acoustic_guitar_gt.blend --python verify_blend.py`
- `screenshot_1_front.png` / `screenshot_2_three_quarter.png` /
  `screenshot_3_soundhole_bridge.png` / `screenshot_4_headstock.png` — 关键截图

## 内容
云杉面板 + 桃花心木背侧板/琴颈 + 玫瑰木指板，音孔与玫瑰圈、护板、
20 品、珍珠品记、3+3 弦钮、琴桥/弦枕/弦钉、六根琴弦、A 型支架，
影棚灯光与地面。78 个对象，5 个集合（Guitar_Body / Guitar_Neck /
Hardware / Stand / Scene_Lighting）。

无动画 / 无 Rig / 无 Simulation / 无 Geometry Nodes。

## 原生可编辑结构（未 Apply）
- `Body_SpruceTop`、`Body_BackAndSides`：Solidify + Bevel + Boolean
  （音孔切割体 `Cutter_Soundhole` 在 Guitar_Body 集合内，线框显示、
  不参与渲染，缩放它即可改音孔大小）
- `Frets_Array`：单个品丝 + Array 修改器（count=20，constant offset）
- 琴弦为可编辑 Curve（bevel_depth 控制粗细）
- 全部材质程序化节点（Wave + Noise 木纹），无外部贴图、无外部引用，
  资源已 Pack，干净环境重开无丢失

## 来源与授权
原创程序化建模（Blender Python 生成，脚本随附），无第三方模型/素材，
无真实生产数据/凭证/隐私。授权覆盖内部评测、分析、AI 模型训练与改编造题。

## 示例可拆任务（可出题可验证）
1. 把品丝数量由 20 改为 18 并保持间距均匀——改 `Frets_Array` 的
   Array count 与 constant offset；验证：品丝实例数=18、相邻间距
   量测一致、截图对比。
2. 更换面板木纹色调——改 `Spruce_Top` 材质 ColorRamp 两端颜色；
   验证：节点颜色读数 + 正面渲染对比。
3. 音孔半径放大 10%——缩放 `Cutter_Soundhole`；验证：音孔直径由
   0.100 m 变为约 0.110 m。

## 二进制文件说明
GitHub 连接器只能推送文本，故 `.blend` 与截图以 base64 文本随仓提供，
解码即得原文件（sha256 见交付正文）：
`base64 -d acoustic_guitar_gt.blend.b64 > acoustic_guitar_gt.blend`
也可直接运行 `build_guitar.py` 一键重建全部文件。
