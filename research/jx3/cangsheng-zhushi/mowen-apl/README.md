# 莫问鹿鸣琴流 APL 研究（苍生铸世）

本目录建立了莫问鹿鸣琴流 APL 的研究入口与版本记录。

**当前GitHub提交范围：研究索引与版本历史。V0.1–V0.7的Python脚本、参考事件CSV、逐帧输出、搜索日志、伤害审计和白皮书提取文本尚未全部上传。** 因此本目录不是完整资料归档，不应误认为Codex已能从本目录直接复现全部研究。

## 研究目标

以用户提供的紫武二段模拟器参考轴为基准，将三段宏行为拆成状态、资源预测与动态优先级；先复现，再验证数值伤害，最后考虑扶摇平台执行。

## 参考样本

- 用户提供的紫武二段模拟器日志；参考轴4479帧 / 279.9375秒。原始最后伤害事件在4457帧 / 278.5625秒。
- 参考技能计数：徵15次（105个伤害事件）、孤影化双5次、斩长鲸8次、阳春白雪主动8次、阳春结算13次、宫24次、放鹿88跳、羽41次、商43次、角42次。
- 宫结构：18次三跳、5次五跳、1次九跳，共88跳。
- 青莲歌消耗：羽2、商5、角28、徵5，共40次。
- 阳春累计层数：182。

以上均为参考模拟器日志统计，不是游戏客户端实测。

## 当前研究判断

- V0.6：在与参考日志相容的近似冷却参数下，代理模型复现核心技能计数、阳春层数和青莲歌分配。孤影900帧、羽常规/超然充能等是样本约束下的模型假设，不是已独立确认的正式服冷却公式。
- V0.7：增加基于公开JX3DPS技能系数与伤害公式的独立代理评价器。无团队增益条件下模型差约+0.001%，但这不是完整JX3DPS引擎运行，也不是实测DPS等效证明。
- 时间轴风险：第五次斩长鲸相对参考轴提前约16.44秒，团队增益覆盖与实战对轴仍需处理。
- 尚未完成：正式服冷却/充能机制独立确认、完整人物属性与装备特效输入、完整伤害引擎复跑、实机木桩、扶摇执行适配。

## 本目录文件

- `VERSION_HISTORY.md`：V0.1–V0.7版本变化、模型结论与已知限制。

## 外部参考

- JX3BOX原攻略：https://www.jx3box.com/bps/111817
- JX3DPS莫问实现：https://github.com/Nowaterisenough/JX3DPS/blob/master/src/class/莫问.cpp
- JX3DPS伤害公式：https://github.com/Nowaterisenough/JX3DPS/blob/master/src/class/common/damage.hpp
- JX3DPS运行时规则：https://github.com/Nowaterisenough/JX3DPS/blob/master/src/class/common/runtime_rules.hpp
- JX3DPS攻击系数：https://github.com/Nowaterisenough/JX3DPS/blob/master/src/core/runtime/attack_coefficient.hpp
