# 莫问鹿鸣琴流 APL 研究（苍生铸世）

本目录归档莫问琴流 APL V0.1–V0.7 的研究过程、参考数据、动态策略原型、参数搜索与伤害审计。

**重要：当前归档不是可直接运行的扶摇 APL，也不是已经通过正式服实测的完美循环。** V0.6/V0.7 的核心技能计数与伤害评价来自以单条参考样本校准的代理模型；V0.7 的约 +0.001% 差值不是完整 JX3DPS 引擎运行或实测 DPS 等效证明。

## 本次归档内容

- `VERSION_HISTORY.md`：V0.1–V0.7 迭代记录与限制。
- `archive/mowen-apl-research-bundle.tar.xz.b64`：完整研究资料包的 Base64 编码文件。下载后执行：
  ```bash
  base64 -d mowen-apl-research-bundle.tar.xz.b64 > mowen-apl-research-bundle.tar.xz
  tar -xJf mowen-apl-research-bundle.tar.xz
  ```
- 资料包内含 APL Python 源码、版本参数、搜索记录、关键时间轴和审计CSV、用户提供的参考事件CSV、白皮书文字提取版及来源清单。

## 参考样本

- 用户提供的紫武二段模拟器日志；参考轴为 4479 帧 / 279.9375 秒。原始最后伤害事件在 4457 帧 / 278.5625 秒。
- 参考技能计数：徵15（105个伤害事件）、孤影化双5、斩长鲸8、阳春白雪主动8、阳春结算13、宫24、放鹿88跳、羽41、商43、角42。
- 宫结构：18次三跳、5次五跳、1次九跳，共88跳。
- 青莲歌消耗：羽2、商5、角28、徵5，共40次。
- 阳春累计层数：182。

这些是参考模拟器日志统计，不应表述为游戏客户端实测。

## 当前研究判断

- V0.6：在与参考日志相容的近似冷却参数下，代理模型复现了核心技能计数、阳春层数和青莲歌分配。孤影900帧、羽常规/超然充能等是样本约束下的模型假设，不是已独立确认的正式服冷却公式。
- V0.7：增加基于公开 JX3DPS 技能系数与伤害公式的独立代理评价器。无团队增益条件下的模型差约 +0.001%，但由于同源样本校准、缺少完整人物面板和完整原生引擎运行，不能据此证明真实 DPS 等效。
- 时间轴风险：第五次斩长鲸相对参考轴提前约16.44秒，团队增益覆盖与实战对轴仍需处理。
- 尚未完成：正式服冷却/充能机制独立确认、完整人物属性与装备特效输入、完整伤害引擎复跑、实机木桩、扶摇执行适配。

## 外部参考

- JX3BOX 原攻略：https://www.jx3box.com/bps/111817
- JX3DPS 莫问实现：https://github.com/Nowaterisenough/JX3DPS/blob/master/src/class/莫问.cpp
- JX3DPS 伤害公式：https://github.com/Nowaterisenough/JX3DPS/blob/master/src/class/common/damage.hpp
- JX3DPS 运行时规则：https://github.com/Nowaterisenough/JX3DPS/blob/master/src/class/common/runtime_rules.hpp
- JX3DPS 攻击系数：https://github.com/Nowaterisenough/JX3DPS/blob/master/src/core/runtime/attack_coefficient.hpp
