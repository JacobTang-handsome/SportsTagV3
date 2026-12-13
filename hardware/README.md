# Core EVT-A 电路笔记

## 电路

四层 FR-4，外层走信号并铺地，In1 为地，In2 为 3.0 V。0.15 mm 走线，通孔外径 0.45 mm、孔径 0.20 mm。模块天线朝负 Y 板边，采用 KiCad 模块封装的禁布区。保持天线一侧远离电池引线、涂层及金属配件。装壳后需重新测距离和掉线率。

| 位置 | 设计与复核事项 |
|---|---|
| U1 | [Raytac 512KV2 数据表](https://s3.amazonaws.com/snapeda/datasheet/MDBT42Q-512KV2_Raytac_Corporation.pdf) 以模块顶视图和针脚表为准。9 DEC4、10 DCC 悬空，11 VDD。使用内部 LDO 和低频 RC。核实到货版天线净空、背焊盘、去耦和极性 |
| U2 | [ST DS14623](https://www.st.com/resource/en/datasheet/lsm6dsv320x.pdf) 主 SPI 四线，SDx、SCx 接地，辅助输出悬空。C2/C3 100 nF。靠近圆周的偏心量 8 mm 要写入安装标定，转动会产生附加切向与向心加速度 |
| U3 | [Winbond 64 Mbit](https://www.winbond.com/hq/product/code-storage-flash/qspi-nor/w25q-jv/?__locale=en&partNo=W25Q64JVSSIQ) 208 mil SOP8，独立 SPI，WP/HOLD 接 VDD。不要替换为 150 mil 窄体 |
| U4 | [MCP73831](https://www.microchip.com/en-us/product/MCP73831) 4.2 V 版，49.9 kΩ 设定约 20 mA。BAT 与系统共线，未做电源路径分离、NTC 或电量计。必须使用有过充、过放、短路保护且允许此充电电流的单节电池。核对系统负载是否影响充电终止，首板先用电池模拟器验证，未验证前不做封装充电 |
| U5 | [TLV75530PDBVR](https://www.ti.com/lit/ds/symlink/tlv755p.pdf) 固定 3 V，EN 接 BAT。低电量下要实测掉压及闪存写入下限 |
| J1 | USB4125-GF-A，CC1/2 各自 5.1 kΩ 下拉，仅 5 V 输入。核对圆边对插头包胶、焊脚和板厚的限制。无独立 TVS、保险丝和 VBUS 检测，量产前增加端口防护并测试 |
| 被动件 | 电阻按 1% 选，陶瓷电容 X5R/X7R，额定 ≥10 V 并复核直流偏压下有效容量。按 parts.csv 的 0402/0603 英制封装核对 |

TP1 BAT、TP2 GND 供电池引线。TP3 SWDIO、TP4 SWCLK、TP5 P0.21、TP6 3 V 参考、TP7 GND。复位功能取决于 UICR。先测短路和引脚方向，再用限流电源从 BAT 测试，USB 和电池均断开。禁止把 5 V 接入 TP6。

## 可复核结果

KiCad 10.0.6。ERC 0 错误、0 警告。自定义符号全部使用 passive 类型，ERC 不验证驱动方向、额定值或供电正确性。对比导出的原理图 XML 和重新载入的板文件，84 个唯一已连端子一致，重复 SH 编号合并，未连接 0。26 个封装的 courtyard 包围框无同面重叠。独立几何检查的异网铜最小间隙 0.150 mm、板边余量 0.441 mm，覆盖走线、矩形焊盘包络和过孔，不计铺铜、阻焊、锡膏及孔加工误差。

**完整 PCB DRC 未通过执行阶段。** 当前 macOS 环境的 KiCad CLI 在 BOARD_COMMIT 调用 macOS 窗口服务时退出 134。独立检查不能替代 DRC。未发布量产 Gerber。投板前用 KiCad 重铺铜并执行下列命令，逐条核实及关闭违规，核对未连引脚和库封装差异。

~~~sh
kicad-cli sch erc -o erc.rpt Core.kicad_sch
kicad-cli pcb drc --refill-zones --schematic-parity --all-track-errors -o drc.rpt Core.kicad_pcb
~~~

## 复现

在本目录的副本中执行。run 覆盖 CAD 文件并重新生成 UUID。需要 KiCad 10.0.6 自带的 pcbnew、官方封装库、clang++ 和 Python 3.9。已交付 CAD 可直接编辑。更改 CAD 后不要直接运行生成脚本覆盖人工修改。

~~~sh
K=/Applications/KiCad/KiCad.app/Contents
export FP="$K/SharedSupport/footprints"
export PATH="$K/MacOS:$K/Frameworks/Python.framework/Versions/3.9/bin:$PATH"
sh run
kicad-cli sch erc -o erc.rpt Core.kicad_sch
~~~

脚本中的焊盘表和布线表是生成时的快照。手改 PCB 后须重新检查。设计沿用 KiCad 官方封装，遵循 [KiCad 库许可](https://www.kicad.org/libraries/license/)。
