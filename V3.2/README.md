# SportTag Core V3.2 · 3 台工程样机候选

**2026-12-26 · 暂停投板。** 已有可编辑的 [KiCad 原理图](Core.kicad_sch) 和 [PCB](Core.kicad_pcb)。尚未运行本版 KiCad 10 重新铺铜、DRC、ERC 或工厂 DFM。不得把 V3.1、EVT5 的任何 Gerber、钢网、坐标、外壳、报告用于本版。文件仅供工程评审，无订单、无生产放行。V3.1/EVT5 留作对照。

建议一批 3 台相同 PCBA，A 保持可开壳作台架基准，B 做带电池装壳与安装重复性，C 用作同条件复测和备机。两台时由 B 兼任复测，先完成非破坏测试。详见 [投产核对表](RELEASE.md)、[工厂询价](RFQ.md)、[2/3 台物料](RFQ-BOM.csv)、[探针位置](Probe.csv)、[测量补偿](MEASUREMENT.md)。

## 电源与射频

|节点|实际连接|必须实测的限制|
|---|---|---|
|J1|仅 5 V 供电，CC1/2 各 5.1 kΩ 下拉，D1/2/3 为 TPD1E10B06DPYR，分别接 VBUS、CC1、CC2 至地|无 PD 或 USB 数据。器件用于瞬态静电防护，不承担持续过压、反接、熔断。检查 VBUS 支路长度、ESD 回流和热插拔|
|U4|BQ25185DLHR，IN=USB，BAT 只供电池支路，SYS 接 U5 的 IN 和 EN。/CE 接地，STAT1、STAT2 悬空|使能由硬件固定，固件不能禁止充电。无直接充满信号，需测电芯支路，严禁把 VBUS 存在视为充满|
|R6|ILIM/VSET 24 kΩ ±1%，4.20 V 单节、输入限流档 100 mA|核对阻值、防错料和插拔启动后的设置。输入限流与电芯充电电流不同|
|R1、C10|ISET 20 kΩ ±1% 并联 50 pF C0G，按 300 AΩ / 20 kΩ 得标称 15 mA，终止约 1.5 mA|低于数据表 ≥40 mA 的 ±10% 规格条件，不能用该容差承诺上限，也不把 1.5 mA 当作保证值。先用电池模拟器验证|
|C5、C6、C9|BAT、IN 各 4.7 µF，SYS 10 µF，均为 10 V 陶瓷|按温度、偏压和容差核实有效容量 ≥1 µF。复核 SYS 走线、去耦环路和 GND 散热焊盘|
|TP1/2/8|电池正、负、TS/MR。选带保护的 1S 4.2 V 三线电池，NTC 接负极，25°C 10 kΩ，B25/85=3435 K|电芯型号未定。优先寻找 ≥40 mAh、厂家允许本设计实测最大充电电流且有余量的型号，确认温区和线序。不沿用两线 22 mAh 电芯，不允许固定电阻替代实机热敏电阻|
|TP8|工厂关断共用 TS/MR，依 TI 时序在有效输入下拉低超过 tLPRESS 后移除 VIN，再接有效 VIN 唤醒|仅供工装，正常采集时探针高阻。没有日常按键开关，没有物理电池隔离|
|U5、TP6、TP9|TLV75530 稳压至 3 V；TP6 为 VDD 参考，TP9 为稳压前 SYS|电池接近放空时 LDO 会掉压。TP9 可能高于 3 V，禁止当 SWD 参考|
|R7/R8|100 kΩ 等值分压到 U1-15，P0.02/AIN0，5 V 对应约 2.50 V|尚未接入固件。用 SAADC 和滞回判断，在供电升降和关断时测反灌，核实 acquisition time 与 50 kΩ 源阻抗。不得用推挽输出驱动|
|U1/U3|25.4 mm 圆板，四层，1 mm 厚。U3 由 y=−1.70 移至 −0.75 mm。板心为原点，顶视右、下为正|Flash 标称宽 5.30 mm，靠天线侧边 y=−3.40 mm，与缺口边 y=−4.10 mm 相隔 0.70 mm。须核最大包络和贴装偏差，尚无 RF 实测|

四层禁铜范围为 y < −7.2 mm 全宽，加 x = −0.5 至 3.9 mm 且 y = −7.2 至 −4.1 mm 的缺口。保留 U1 本体禁布及无可选 40/41 焊盘的封装。内层为 GND 和 VDD，顶底层 GND 铺铜。V3.2 文件只含区域边界，**没有预填充铜皮**。U4 采用 TI DLH0010A 底面镜像，散热焊盘接 GND，0.85 × 1.38 mm 钢网开口，采用焊盘外接地过孔。D1–D3 使用 TI DPY0002A。自定义封装须复核阻焊、镜像、焊膏、露铜与 X-Ray 工艺。

## 检查证据和复查入口

- 已在 JavaScript 运行时执行 [图板数据比对](parse.cjs)、[几何检查](check.cjs) 与 [合成数据测试](test.cjs)。快照对应 36 个位号（27 个装配件及 9 个测试点）、138 个有编号的物理焊盘、23 个网络、212 段 0.15 mm 线、49 个外径 0.50 mm / 钻孔 0.30 mm 过孔。最小异网铜间距 0.15 mm，按 0.14 mm 规则筛查。独立脚本将同一内层电源网上的贯通接点视为相连，未检查实际铜皮孤岛、热焊盘和生产公差。两个文件由同一引脚表生成，匹配不能证明原厂管脚正确。符号沿用被动引脚，ERC 无法识别全部电源方向错误。
- 从此目录运行 `node parse.cjs && node check.cjs && node test.cjs`。使用 Node 18+。在配有 KiCad 10、kicad-cli 和可导入 pcbnew 的 Python 3 的环境运行 `sh review.sh`，在临时副本中重新填充、DRC、ERC、XML 对照、导出供复核的 Gerber 和贴片位置，扫描天线区铺铜。未在本次环境执行该脚本。临时输出不能直接下单。改板后重新导出 pads.txt、routes.txt 和 BOM 并复核差异，勿绕过失败项。
- 原厂依据见 [BQ25185 Rev B §4、5、6.3、封装示例](https://www.ti.com/lit/ds/symlink/bq25185.pdf)、[TPD1E10B06](https://www.ti.com/lit/ds/symlink/tpd1e10b06.pdf)、[TLV755P](https://www.ti.com/lit/ds/symlink/tlv755p.pdf)、[Raytac Version P](https://www.raytac.com/upload/download_files/38a8a4a0aff945d8484507d60058109b.pdf#page=10)、[ST 驱动](https://github.com/STMicroelectronics/lsm6dsv320x-pid/blob/master/lsm6dsv320x_reg.c)。采购前重新核对订货型号和资料版本。
