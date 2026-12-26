# DC Motor Control Lab

[English](README.en.md) · [实验报告](docs/experiment-report.md)

面向自动化专业的直流电机闭环控制仿真实验。使用 Python 标准库建立电气与机械模型，比较 PI 控制器在电压饱和和负载阶跃下的表现。无需硬件、MATLAB 或第三方依赖。

## 快速运行

需要 Python 3.10 或更新版本。在本目录运行

```bash
python -m motorlab
python -m unittest discover -s tests -v
```

启动本地交互界面

```bash
python -m motorlab.web
```

在浏览器打开 http://127.0.0.1:8765 。可以调节增益、负载、电压和目标转速，对比默认工况，切换转速、电流、电压曲线，导出采样数据。搜索按钮在固定的默认负载工况下整定 PI，并将界面参数恢复到该工况。服务仅监听本机地址。

运行整定与数值验证

```bash
python -m motorlab.validate
```

结果写入 `results/validation.json`。搜索遍历 30 组 PI 增益，目标函数综合归一化误差积分、控制量平方积分和超调惩罚。方法与限制见[实验报告](docs/experiment-report.md)。

## 系统结构

```mermaid
flowchart LR
    R[目标转速] --> E[误差]
    E --> PI[PI 与条件积分]
    PI --> U[电压限幅]
    U --> M[电机模型]
    L[负载阶跃] --> M
    M --> W[转速]
    W --> E
    M --> D[曲线与指标]
```

实验输出保存在 `results/`。可用 `python -m motorlab --output my-results` 指定目录。

## 实验结果

![转速响应](results/speed.svg)

默认目标转速为 100 rad/s，供电电压限制为 ±24 V，在 1.5 s 时施加 0.3 N·m 负载阶跃。对比无负载、带负载且启用抗积分饱和、带负载且关闭抗积分饱和三组实验。

| 工况 | 超调量 | 最终误差 |
|---|---:|---:|
| 无负载 | 0% | 约 0 rad/s |
| 负载阶跃，启用抗饱和 | 0% | 约 0 rad/s |
| 负载阶跃，关闭抗饱和 | 46.1% | 约 0 rad/s |

启动时电压达到上限。关闭抗饱和后，积分项继续累积，导致转速明显超调。负载施加后，控制器提高电压以恢复转速。上述数值来自本仓库默认参数的仿真。

## 模型

电枢控制直流电机的状态为电流 i 和角速度 ω。

- 电气方程：L di/dt = u − Ri − Keω
- 机械方程：J dω/dt = Kt i − bω − τL
- PI 控制：u_raw = Kp(r − ω) + Ki ∫(r − ω)dt
- 输出电压限制在 ±24 V。条件积分在饱和且误差推动进一步饱和时暂停积分。

默认参数位于 `motorlab/model.py`，采用 SI 单位。积分使用固定步长前向欧拉法，默认步长 0.5 ms。模型忽略磁饱和、库仑摩擦、传感器噪声和驱动器动态，参数为教学示例值，尚未通过实物验证。

## 目录

```
motorlab/model.py       电机、控制器、仿真和指标计算
motorlab/__main__.py    命令行实验及 SVG 绘图
motorlab/web.py         本地 Web 服务
motorlab/dashboard.html 交互界面
motorlab/experiments.py 参数搜索和收敛实验
motorlab/validate.py    生成验证报告
tests/test_model.py     单元测试
tests/test_experiments.py 整定、收敛和 HTTP 测试
results/                默认实验的 CSV、曲线和指标
docs/                   实验报告
.github/workflows/      GitHub Actions 测试
```

CSV 包含时间、目标转速、实际转速、电流、电压和负载。metrics.json 包含达到目标 90% 的时间、进入并保持在 ±2% 范围内的时间、超调和最终误差。调节时间按整个仿真窗口计算，因此负载扰动会影响该指标；未在窗口内稳定时返回 null。

## 修改实验

在 Python 中调用模型即可调整参数。

```python
from motorlab.model import Controller, simulate, metrics

rows = simulate(controller=Controller(kp=0.6, ki=6.0), load=0.2)
print(metrics(rows))
```

建议分别改变 Kp、Ki 和负载，观察响应与电压限制的关系。改变积分步长时应检查数值收敛性。测试覆盖电压限制、转速跟踪、负载响应和非法步长。
