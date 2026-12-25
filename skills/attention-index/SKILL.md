# DingTalk Attention Index / 钉钉注意力索引

## 何时使用

按教学周处理已经合法取得并脱敏的钉钉消息，把事项分为 `to_do`、`take_note`、`remember` 三类，每类最多 5 条。消息少时少保存，不凑数。当前实现接收结构化 JSON，不直接登录或抓取钉钉。

## 输入

JSON 数组，每条包含：`id`、`date`（YYYY-MM-DD）、`source`（不含姓名的来源类别）、`summary`（一行脱敏摘要）、`text`（仅用于分类的文本）。真实输入放在被 Git 忽略的 `real-data/`，不要提交。

## 步骤

1. 校验必需字段与 ISO 日期。
2. 优先识别明确行动和截止时间；改进版识别“自愿、可选、任选、不作提交”等可选语义，但“必须、务必、需要”仍优先。
3. 识别跨周有效的规则或方法为 Remember；其余可选资源为 Take note；无价值内容忽略。
4. 输出去标识化摘要、日期、来源、分类理由和可选截止时间，不输出 `text`。
5. 以“日期 + 来源 + 摘要”的 SHA-256 截断指纹去重；与已有周结果合并后，各类按日期稳定排序并截取前 5 条。

## 输出

周记录 JSON：三个列表、`index_version`、隐私说明和统计（输入数、重复跳过数、忽略数、保存数）。它可作为 GBrain ingestion 的输入。

## 如何测试

```bash
python3 -m study_skills.cli attention --input examples/attention-messages.json --version before --output evidence/attention-before.json
python3 -m study_skills.cli attention --input examples/attention-messages.json --version improved --output evidence/attention-after.json
python3 -m study_skills.cli attention --input examples/attention-messages.json --existing evidence/attention-after.json --output evidence/attention-after.json
python3 -m unittest tests.test_all.AttentionTests -v
```

预期：改进前自愿讲座进入 To do，改进后进入 Take note；重复运行不增加事项。

## 已知局限

- 规则不能覆盖所有自然语言，隐含动作、复杂否定、反讽和跨消息上下文可能误判。
- 指纹相同能去重，但改写后的同一事项可能需要人工合并；每类超过 5 条时截断也可能漏掉重要事项。
- 当前没有真实钉钉连接器，也没有对 15 周真实消息验证；虚构样例通过不代表真实准确率。
- 摘要必须由使用者或上游模型先去标识化；本模块不会自动识别人名。
