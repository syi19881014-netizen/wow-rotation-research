莫问 V0.7 数值审计（不是新APL策略；固定使用V0.6参数）
运行：python mowen_v07_damage_proxy.py；python mowen_v07_timing_stress.py
仅标准库，参考日志由用户提供。参考轴4479帧。模型以原始事件校准，并使用公开源码系数和预设面板计算连续期望分数；不代表完整JX3DPS数值，未验证装备、真实团队buff公式、取整、随机触发或实机延迟。普通DOT按样本推断超然挂商后羽提前3跳、其他2跳；快照/实时曲风另做敏感性测试。青莲剑·羽按开源实现将一次日志伤害记为3段，双方相同约定。团队压力测试仅用500个伤害帧的标签采样，假设每标签增加5/10/20%伤害，不是实际团队增益数值。参考样本同源校准，不是独立验证。
来源： https://github.com/Nowaterisenough/JX3DPS/blob/master/src/class/莫问.cpp
https://github.com/Nowaterisenough/JX3DPS/blob/master/src/class/common/damage.hpp
https://github.com/Nowaterisenough/JX3DPS/blob/master/src/core/runtime/attack_coefficient.hpp
无团辅代理相对差 +0.00103478%，9组属性/规则敏感性均接近0；不能据此称真实DPS相等。团队增益假设压力测试42组，差 -0.334% 至 +1.303%。第五鲸提前16.4375秒，需独立确认爆发轴与实际面板。当前容器git无法解析github.com，完整引擎未执行。
