# SportTag Core · Gen 3

**EVT-A · 工程验证设计，未投板。** 同一颗传感器装在不同器材的尾部，离线记录挥动，训练后用 BLE 提取片段。首版优先验证棒球。所有尺寸为设计标称值，图中右侧为简化剖面，下方为从布线数据绘制的焊盘和走线。

![Core engineering overview](mechanical/Review.svg)

| 入口 | 内容 |
|---|---|
| [KiCad 10 工程](hardware/Core.kicad_pro) · [原理图](hardware/Core.kicad_sch) · [PCB](hardware/Core.kicad_pcb) | 下载整个仓库后打开工程，保留同目录的符号库和库表 |
| [BOM 与坐标](hardware/parts.csv) · [焊盘网络](hardware/pads.txt) | 坐标单位 mm，圆心为零，向右和向下为正，从正面透视。不是贴片机输入 |
| [杯体](mechanical/Cup.stl) · [顶盖](mechanical/Lid.stl) · [弹性防护套](mechanical/Boot.stl) | 三个独立 STL，保留装配坐标。Boot 要用弹性材料 |
| [装配与底座](mechanical/assembly.scad) · [结构说明](mechanical/README.md) | 可拆护套、定向压环、棒球及两种球拍试配模板 |
| [固件](firmware/main.c) · [BLE 客户端](firmware/client.py) · [台架步骤](firmware/README.md) | S132 6.1.1，nRF52832 xxAA，SWD 下载 |
| [电路与检查记录](hardware/README.md) | 选型、风险、重建、首件验证顺序 |

## 设计取舍

- 圆板 Ø25.4 × 1.0 mm。裸装 ST LSM6DSV320XTR，保留低量程、高量程与陀螺仪。Raytac MDBT42Q-512KV2 集成蓝牙射频部分，省掉 XIAO、外置 IMU 转接板和 microSD 卡座。沿用 nRF52 生态，需重新编译固件。
- 单节带保护电池，USB-C 只充电。机身硬壳 Ø28.5 × 13.2 mm，装护套按 Ø30.1 × 13.95 mm 预留。没有线圈和充电底座。两面贴片、四层板、小批模块有成本，尚无同量采购和贴装报价，暂不承诺降本比例。
- 通过 BLE 启动，断开手机仍可采集。标称 480 Hz，陀螺阈值触发，保留 720 帧原始值。每段预留 16 KiB，8 MiB 可放 512 段，满后停止。离线思路参考 [Blast 训练后同步](https://blastmotion.com/support/general/upload-offline-swings/)，本项目采用独立协议。
- 首板仅限实验。没有完整 PCB DRC 签核、装壳射频测试、防水防尘等级或高速安装许可。高速稳定性为设计假设。首版不输出绝对棒速、击球判定和人体姿态。

## 验证次序

1. 完整 DRC 和封装逐针复核。打印结构件，拿实物接头、电池、球棒和球拍复尺。用惰性假电池做堆叠和冲击试验。
2. 电源、SWD、传感器与闪存分项检查。完成充电和热测试，确认带载终止条件。
3. 先空板后合壳测试采样、BLE 和完整片段校验。对比裸机、金属棒尾、握持遮挡三个状态。
4. 独立验证防护套和安装件，再进入受控动态试验。切勿把未经验证的试配件直接用于挥棒或击球。
