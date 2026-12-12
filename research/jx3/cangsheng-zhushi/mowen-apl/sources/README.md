# 数据与来源

- 紫武二段模拟器导出：`data/mowen_reference_events.csv` 是标准化的 1,975 条模拟事件。`data/mowen_simulator_export_tables.csv` 保留了 19 张表的表号和行号；其 1,976 行含一行重复表头，去掉后与标准化文件的事件顺序、值完全一致。两份 CSV 只有技能、事件类型、增益与相对帧/秒（另有表号和行号），不是玩家或实机战斗日志。
- 肆野火的《莫问PVE琴流宏选手白皮书（苍生铸世）》：[剑网3魔盒原攻略](https://www.jx3box.com/bps/111817)。白皮书文字提取件和图片清单不收录于公开仓库。
- V0.7 数值代理参考 JX3DPS；具体源码 blob 哈希见 `artifacts/mowen_v07_damage_proxy.py` 文件头。[MIT 许可证原文](JX3DPS-MIT.txt)。
- 独立的原生引擎对照：JX3DPS [固定版本说明](https://github.com/Nowaterisenough/JX3DPS/blob/1684ddb4ecfce3556642c1a86f94a665c0c35e21/docs/season50_rotations.md)、[莫问输入 fixture](https://github.com/Nowaterisenough/JX3DPS/blob/1684ddb4ecfce3556642c1a86f94a665c0c35e21/tests/runtime/fixtures/mw_inputs.inc)。
