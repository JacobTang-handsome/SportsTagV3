# SportTag Core V3.3C · 无电试装与采集台架

2026-12-29。未投产、未上板、未充电。沿用 [V3.3B PCB](../V3.3B/README.md) 和 [触发器](../firmware/trigger.h)，保留旧工程。请取得完整仓库。C 的客户端、Flash 格式和固件必须配套使用。

![装配剖面和线缆试配](fit/SportTag-C.png)

## 机械试装

[7 个 STL 和试制说明](fit/SportTag-C-fit.zip) · [打印与装配顺序](fit/PRINT.md) · [参数模型](fit/make.py)

采用三点压盖限制轴向移动，托盘加上下限位柱，内外双键配合选配垫片消隙。横梁需要独立织带锚点，不能依靠盖子本身。接收座底部和侧面封闭，槽内平垫圈与盖面接触。运动时无法插线。台架上拆盖取出内壳才能接线，真实 USB 插拔、线束、锚点、防脱、密封和 RF 未验证。

这是验证用结构。板径 25.4，内壳直径 30.4，接收座筒身直径 35.2，带耳外座约 40.1 × 39.82，加横梁后最长方向 44，高 21.75 mm（不含螺钉、螺母、织带和器材连接件）。不能把外座尺寸当作成品瓶盖尺寸。电池假件顶面至盖 0.95 mm，尚未计入胶层、膨胀与翘曲。

在 fit 目录用 Python 3.14、manifold3d 4.0.0、numpy 2.6.0 运行 `python3 make.py`。程序检查 7 个刚性模型和就位压缩垫圈的 28 对静态交集、板/托盘/内壳各 61 个 Z 向装入位置、12 × 5 mm 线头包胶量规。导出前检查每个 STL 单实体、非退化三角面和每边共享两次。名义尺寸模拟通过。局限包括离散步进、简化器件、没有考虑变形或实物公差，未模拟螺钉和织带。另装 Pillow 并有 macOS 对应字体时，可用 `python3 render.py` 重绘。ZIP SHA256 为 a5815c0bb61dd07dc215842509766285cf396b112e83da7fedfbc328f05c79f9。

## 电源

[电芯和引线](POWER.md) · [台架验收表](power-check.csv) · [温度边界计算](power.py)。采购基型 LiPol LP401313，需定制无插头三线包。当前开机保持禁充，只有模拟计算，未取得定制料号、实测或签样。机械试装使用无电假件。

## 采集台架

在 logger 目录运行 `sh test.sh`，需要 C11 编译器、地址与未定义行为检查器、Python 3 及 Node。运行 `sh build.sh` 使用与 [旧版工具链](../firmware/README.md) 相同的 Seeeduino 1.1.13、nRF52832 和 Nordic S132 6.1.1。输出 build/v33c.hex 只含应用，不含 SoftDevice。启动地址 0x26000，RAM 起点 0x20003600。禁止将其他型号蓝牙协议栈与其混用。主机编译和模拟通过，不代表 SWD 下载、启动、电流、时序或 BLE 已验证。

- [ST AN6119](https://www.st.com/resource/en/application_note/an6119-lsm6dsv320x-6axis-imu-with-ai-highg-accelerometer-and-embedded-sensor-fusion-for-highend-applications-car-crash-detection-stmicroelectronics.pdf) 第 9 节。目标 480 Hz，FIFO 连续模式。陀螺、低 g、高 g、时间戳四类使用 1、2、29、4 标签。按同一 TAG_CNT 聚合，每帧 24 字节含 32 位 tick，约 96 ticks/帧。秒数根据每台 INTERNAL_FREQ_FINE 还原。对 tick 回绕、重复标签、缺少通道、时隙跳变及溢出处理，丢弃不连续的候选片段。估算漏帧只覆盖可推断的时间戳跳变，不能精确恢复溢出损失。
- 当前主循环轮询 FIFO 水位并排空，没有使用 INT1 中断。每次写入至多一页并读回验证，仍有单页阻塞。256 个 FIFO 字约覆盖 133 ms，目标最坏服务间隔小于 60 ms，必须用逻辑分析仪实测。720 帧一段，运动模式含触发帧及之前共 192 帧，随后 528 帧。静态模式自动采满一段。双缓冲轮换写入，未及时写完则计 backlog。片段内第二次动作不会另存，重触发前需再积累 192 帧。
- 仅用全擦空且可用于测试的 W25Q64。新槽 20 KiB，最多 409 个，不擦除、不循环覆盖。每段 72 字节头、17280 字节数据和独立 CRC32/提交标记。先检查空槽再写入，断电后的未提交槽占号且禁止读取。外来标记或撕裂的 magic 会进入故障停机，不能自动修复。先备份旧数据，禁止新旧格式混写。0x509 为槽标记不符，0x50a 为空槽残留，0x502/503 为写超时或比对失败。
- BLE 测试名 SportTagC，未鉴权，只在隔离台架使用。协议与旧版不同。客户端需 bleak，范围内只保留一台测试设备。只读已提交槽，一次回传 964 个带顺序号的数据包。每段记录板 ID、版本、硬件时间戳、饱和掩码及累计异常计数。CSV 与 JSON 配对保留，禁止以 BLE 到达时间替代采样时间。

### 上板后的验证顺序

1. 完成 [B 版电气前置检查](../V3.3B/RELEASE.md)，限流模拟电池供电，不接实际电芯。先核查 SWD、器件 ID、各电源轨、禁充和引脚。只用空白测试闪存。
2. `python3 client.py status` 看已占槽。将器材 +Z、+X、+Y 依次朝上，各稳定后执行一次 `python3 client.py pose`，保持至少两秒并等 status 显示 active、writing 均为 False。按实际槽号执行 `python3 client.py read 0` 等。不要在写入期间切换状态。
3. 用三份 CSV 按 [标定说明](../V3.3B/MEASUREMENT.md) 执行 align.cjs 与 compensate.cjs，输入实测的三轴安装偏移。对照六面、转台、独立时基和外部参考，确认轴向、灵敏度、通道延迟及时间戳单位。实物对齐前不发布精度。
4. `python3 client.py arm` 后做受控动作，执行 `python3 client.py stop`，等写入完成。用 `python3 client.py diag` 对比启动以来计数增量，检查 overrun、bad_tag、broken、gap、missing_estimate、backlog、partial 和峰值水位。stop 会中断未完成的片段。检查 JSON 的 limits 位 0/1/2 分别表示陀螺、低 g、高 g 接近量程。静态误触、温漂和量程仍需逐台验证。
5. 每台 100 段，完整读回，覆盖通信、写忙、异常断电与故障注入。正常工况目标为零断帧、零 CRC 错、零溢出、零异常复位。故障工况必须能识别坏段。上板结果留空待填，主机模拟结果见 [run.txt](run.txt)。
