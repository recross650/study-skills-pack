# Learner Profile / 学习者画像

## 何时使用

根据本人作业或自测中的去标识化证据更新技能状态、置信度和复习队列；当自动判断不符合实际时，允许学习者明确纠正。

## 输入

证据 JSON 数组：`id`、`date`、`skill`、`demonstrated`（布尔值）、`evidence`（简短证据说明）。可选纠正 JSON：`date`、`skill`、`status`、`reason`。真实画像放入 Git 忽略的 `real-profiles/`。

## 步骤

1. 按证据 ID 去重，将新证据追加到对应技能并按日期排序。
2. 根据证据数量和展示成功比例计算有限置信度；少量证据显式标注不确定性。
3. 自动给出“初步掌握”或“待复习”，低置信度技能进入复习队列。
4. 若提供学习者纠正，保留原证据和纠正记录，以纠正状态覆盖自动状态，并记录日期、理由和 `actor: learner`。
5. 后续新证据可再次触发复核，不删除历史。

## 输出

画像 JSON：各技能状态、0–1 置信度、不确定性说明、证据列表、更新时间、学习者纠正和复习队列。

## 如何测试

```bash
python3 -m study_skills.cli profile --evidence examples/profile-evidence.json --profile evidence/profile-before-correction.json
python3 -m study_skills.cli profile --evidence examples/profile-evidence.json --correction examples/profile-correction.json --profile evidence/profile-after-correction.json
python3 -m unittest tests.test_all.ProfileTests -v
```

虚构证据先将“测试设计”设为“初步掌握”、置信度 0.55；学习者因异常输入覆盖不足将其纠正为“待复习”。

## 已知局限

- 置信度是透明的启发式分数，不是统计学概率，也不能证明真实能力。
- 证据质量依赖输入；自动规则不能判断作业是否抄袭或是否独立完成。
- 纠正会覆盖状态，但新证据到来后仍应人工复核；当前没有冲突解决界面。
- 真实画像属于敏感信息，不应提交到仓库，即使仓库是私有的。
