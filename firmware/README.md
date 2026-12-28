# BLE 台架固件

目标为 nRF52832 xxAA 512K/64K，低频内部 RC，外部 SPI0 接 IMU，SPI1 接 Flash。无 XIAO 依赖板。借用 Seeeduino nRF52 1.1.13 包中的 Nordic 头文件、启动系统文件和链接脚本。使用 GNU Arm Embedded 9-2019q4 交叉编译，已完成链接，无实物运行记录。

| 接口 | P0 编号 |
|---|---|
| IMU SCK / MOSI / MISO / CS / INT1 | 15 / 14 / 13 / 17 / 12 |
| Flash SCK / MOSI / MISO / CS | 28 / 27 / 26 / 25 |

在本目录执行 sh build.sh。应用起始 0x26000，RAM 起始 0x20003600。build/core.hex **不含** SoftDevice。用 Nordic 官方 S132 6.1.1 和 SWD 调试器在空白样板验证内存布局，先装匹配协议栈，再装应用。勿使用 S140 或 XIAO 引导程序。调试器检查 failure 变量，0x500 为 IMU ID，0x501 为 SPI 超时，0x502/503 为写入超时/比对失败，0x504 为 Flash ID，0x600 加地址为寄存器读回失败。

## 采集

~~~sh
python3 -m pip install bleak
python3 client.py status
python3 client.py arm
# 断开连接后仍可触发。先在固定台架做受控动作
python3 client.py stop
python3 client.py read 0
python3 test_client.py
~~~

设备名 SportTag3。订阅 54533001-6221-4726-b2a1-db33ab8e41ce 后写入 ASCII 问号、A、S 或 R 加小端 uint16 槽号和起始帧号。回复 5 个小端 uint32，依次为 0xffffffff、已占用槽数、采集状态、CRC32、有效帧数。帧通知是小端 uint16 索引和 9 个 int16 原始值，顺序为角速度、低量程加速度、高量程加速度的 XYZ。客户端验证帧序及整段 CRC 才写 CSV。已用合成数据检查正常、丢帧、乱序、重复和 CRC 错误。断线可重读整槽，偏移读取由协议支持，示例客户端从零开始。

- 从机未鉴权，附近设备能读写控制。仅在受控台架使用，无个人身份数据。正式版需配对、授权及隐私策略。
- 标称 480 Hz，±4000 °/s、±16 g、±320 g。陀螺三轴合成模长严格超过 3500 counts 触发（约 490 °/s，三轴同尺度，尚未扣除零偏）。`test_trigger.c` 在主机上验证 360 个方位、阈值和极值。相比旧单轴条件，斜向动作更容易触发，需实测误触率和槽位占用。前段含触发帧共 192 帧，随后 528 帧。阈值未针对运动标定。轮询陀螺 data-ready 后读三组，尚无 FIFO、独立时间戳或跨通道对齐保证。
- 每槽 16 KiB，0 写入占用标记，4 存 CRC，8 在末尾写零提交，256 开始写 14400 字节。写后读回。断电半写槽会跳过，掉电行为尚待实测。仅用出厂擦空的闪存，当前版本不提供擦除或循环覆盖。写入阶段暂停采集，连续动作可能漏记。满 512 槽需先完整备份再由维护工具处理。
- 未实现深度休眠或充电联动。上板检查休眠、温升和充电终止前，不宜长期封装供电。
