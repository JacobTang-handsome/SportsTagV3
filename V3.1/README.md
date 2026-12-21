# SportTag Core V3.1 · EVT-A1

基于 154044ed 的制造优化。V3.1 的硬件与报价文件均在本目录。上级目录的固件、外壳及安装尺寸继续沿用，不要混用上级的 V3 板文件。尚未下单或实测。

## 报价与打样

- [板厂用 Gerber ZIP](quote/SportTag-V31-Gerber.zip) 含四层铜、双面阻焊/丝印/锡膏、外形、钻孔及层信息。板厂上传时仅选择这个 ZIP。
- [BOM](quote/BOM.csv) 和 [坐标](quote/CPL.csv) 用于双面 SMT 询价。19 个贴装位，正面 8 个、背面 11 个，不含测试点。每板 12 个物料分组。电阻按 1%，陶瓷电容按 X5R/X7R ≥10 V 复核有效容量。采购前确认平台料号、库存、极性和旋转，重点检查模组天线、U2 方向、J1 朝外。坐标为 KiCad 默认绝对原点，mm，圆心 (100,−100)，与 Gerber 同坐标系。
- 5 片单款单板，FR-4，Ø25.4 mm，板厚 1.0 mm，绿油，In1 GND、In2 3 V。拟先双面贴 2 片，起订及拼板以厂商匹配为准。原板 0.20 mm 孔对应试算 ¥320.84；0.30 mm 标准档、TG135、普通测试试算 ¥100，下单助手曾显示 ¥30。价差包含板材与测试选项，未计元件及贴装。此为参数试算，板厂未审核文件。

## 变更与验证

1. 48 个通孔的钻孔/外径从 0.20/0.45 改为 0.30/0.50 mm。保留 0.10 mm 名义环宽。移动三处 GND 和两处 CC 过孔，调整短接线并消除重叠线段。IMU、闪存、SWD、BAT、VDD 信号和电源走线路径未变。电源与地平面已经重铺。
2. 根据 [Raytac MDBT42Q-512KV2 资料第 6–7 页](https://s3.amazonaws.com/snapeda/datasheet/MDBT42Q-512KV2_Raytac_Corporation.pdf)，未使用 P0.24 与 P0.23 时可省略底部焊盘。专用封装移除 40、41 两个未连接焊盘及其锡膏、阻焊开窗，保留两个禁布区。符号同步省略对应 NC 引脚。今后如启用这两脚必须改版。专用封装改编自 [KiCad 官方库](https://www.kicad.org/libraries/license/) 的 Raytac_MDBT42Q。
3. KiCad 10.0.6 图形界面重新填充覆铜后 [DRC](hardware/V31-DRC.rpt) 违规 0、未连 0、封装错误 0。沿用原项目规则，忽略项见报告。独立编辑器未运行内置原理图一致性检查，另用 compare.py 将重新导出的原理图网表与板文件比较，84 个已连端子相符。[ERC](hardware/erc.rpt) 0 错误、0 警告。自定义符号为 passive，不能用 ERC 证明电气选型正确。
4. 独立几何检查最小异网间距 0.150 mm、板边余量 0.441 mm，范围为走线、过孔和焊盘包络。verify.py 对照 48 个钻孔坐标、4 个 USB 固定槽、39 个 U1 铜焊盘、圆形外框、BOM 和双面坐标。SHA256SUMS 用于确认导出文件版本。

直接用 [Core.kicad_pro](hardware/Core.kicad_pro) 打开，保留项目库表和 ST31.pretty。重建时在副本中按上级 hardware/README.md 的 KiCad Python 环境运行本目录 hardware/run。routes.txt 是人工调整后的布线输入，不运行旧版 route.cpp。重建将覆盖工程并生成新 UUID，必须重新 DRC 并导出。verify.py 只用于已重新导出的 quote/gerber 和 quote/pos.csv，执行会重建报价文件及校验清单。

本版仅做制造优化。BLE 距离、采样完整性、供电、充电终止、装壳和安装强度待实测。先做台架验证。
