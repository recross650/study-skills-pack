# Study Skills Pack / 学习技能包

一个可运行、可测试、默认保护隐私的学习系统参考实现。仓库只包含**虚构样例和去标识化运行证据**，不包含真实聊天、真实画像、账号凭据或同学姓名。

公开远端：[github.com/recross650/study-skills-pack](https://github.com/recross650/study-skills-pack)。2026 年 12 月 25 日按仓库所有者要求改为公开，教师可直接访问；原检查点要求私有仓库，此处是有意调整。严禁上传真实聊天、画像或凭据。

> **完成状态：** 四项必需技能、自动化测试、检查点 A 的 15 周不完整记录，以及三项真实自动触发的样例任务均已完成。2026 年 12 月 25 日已通过 task.yungu.org 完成本人账号的真实只读采集，保存 4 项脱敏任务记录；真实 GBrain 新对话也已通过 recall 找到 Remember 及来源，未粘贴笔记。钉钉 15 周处理按所有者要求跳过，三周人工核对未完成。GBrain 项目页未创建，私有重复项清理请求仍待处理。

## 1. 环境与安装

- Python 3.10 或更高版本。
- 核心功能和测试仅使用 Python 标准库，无需安装第三方依赖。
- 可选的日志图片渲染脚本使用 Pillow；不影响核心功能。

```bash
cd study-skills-pack
python3 -m unittest discover -s tests -v
scripts/run-evidence.sh
```

Windows 用户可逐条运行 `scripts/run-evidence.sh` 中的 `python3 -m ...` 命令。

## 2. 信息如何流动

```text
脱敏消息 JSON
   │
   ▼
DingTalk Attention Index ───────► 每周 To do / Take note
   │ Remember
   ▼
GBrain ingestion ◄────────────── 独立进程按关键词检索并返回来源
   │
   ▼
长期笔记 + 来源索引

本人课程只读接口 ──► Yungu Classroom collection ──► 作业/课程 JSON

去标识化作业证据 ──► Learner profile ──► 能力状态 + 不确定性 + 复习队列
                              ▲
                              └── 学习者纠正（保留日期、理由和历史）

本地调度器 ──► 自动触发 Yungu / Attention / GBrain ──► 时间戳日志与产出
```

各模块通过 JSON 文件解耦，可单独测试。真实数据应放在 Git 忽略的 `real-data/`、`real-profiles/` 或 `raw-chats/` 中；更安全的方式是完全放在仓库外。

## 3. 四项必需技能

| 技能 | 文档 | 主要实现 | 示例证据 |
|---|---|---|---|
| GBrain 信息采集 | `skills/gbrain-ingestion/SKILL.md` | `study_skills/gbrain_ingestion.py` | 首次入库、重复入库、独立进程检索 |
| 学习者画像 | `skills/learner-profile/SKILL.md` | `study_skills/learner_profile.py` | 证据更新与学习者纠正 |
| 云谷课堂信息获取 | `skills/yungu-classroom/SKILL.md` | `study_skills/yungu_classroom.py` | 只读成功与失败结果 |
| 钉钉注意力索引 | `skills/attention-index/SKILL.md` | `study_skills/attention_index.py` | 改进前后与同周去重 |

每份 `SKILL.md` 都包含：何时使用、输入、步骤、输出、如何测试、已知局限。

## 4. 一条命令复现功能证据

```bash
scripts/run-evidence.sh
```

脚本只处理 `examples/` 中的虚构数据，生成：

- `evidence/attention-before.json` 与 `attention-after.json`：自愿报名误报的修复。
- `evidence/attention-repeat.txt`：同周重复运行，5 条重复全部跳过。
- `evidence/gbrain-first.txt` 与 `gbrain-repeat.txt`：首次 2 条，重复新增 0 条。
- `evidence/new-chat-retrieval.txt`：新进程只输入“单位”，返回笔记及来源。
- `evidence/gbrain-real-new-chat.json`：真实 GBrain 新对话测试，recall 返回 Remember、来源及可见性，未粘贴笔记。
- `evidence/images/gbrain-new-chat-real.png`：真实新对话最终回答的裁剪界面截图，不含侧栏、账号区域或本地路径。
- `evidence/profile-before-correction.json` 与 `profile-after-correction.json`：证据更新和人工纠正。
- `evidence/yungu-success.json` 与 `yungu-failure.json`：虚构数据的只读成功与失败处理。
- `evidence/yungu-real-success.json`：本人 task.yungu.org 账号的真实只读 DOM 采集，4 项任务，无姓名、票据或凭据。
- `evidence/tests.txt`：7 项自动化测试通过。

`evidence/verification-summary.json` 汇总关键结果；`evidence/README.md` 说明证据边界。真实 GBrain 首次默认 PATH 查找失败，仅补充命令路径与查询词后完成 recall；首次使用旧会话的回答不计为通过。返回 ID 68（`private`）与 69（`world`），项目页未创建，私有重复项移除请求仍待处理。

## 5. 定时任务

`schedules.md` 列出三项建议生产排程、产出和真实自动运行证据。验证使用 `study_skills/scheduler.py` 按绝对时间自动触发，不是手工逐条执行，也不是仅写 Cron 设置。

```bash
python3 scripts/create-runtime-schedule.py
python3 -m study_skills.scheduler evidence/runtime-schedule.json
```

这会创建三个间隔 30 秒的一次性样例验证任务。生产环境应使用真实、去标识化输入并选择系统调度器；当前没有把虚构任务安装为长期 Cron。

## 6. 检查点文档

- `docs/checkpoint-a-semester-attention-record.md`：15 周全部列出；因无真实消息，全部如实标为不完整，并附虚构样例功能验证。
- `docs/checkpoint-b-submission-notes.md`：技能包核对表、证据边界和 4 句反思。

## 7. 安全规则

1. 不提交密码、Cookie、令牌、真实聊天、真实画像或姓名；`.gitignore` 提供第一层保护，但人工检查仍不可省略。
2. 云谷真实适配器只允许 HTTPS GET，令牌只从环境变量读取，错误日志不记录 URL、请求头、响应正文或凭据。
3. 索引只输出摘要、来源类别和理由，不保存输入的聊天原文。
4. 若凭据曾进入 Git，仅删除文件不够：应立即更换或撤销凭据，清理历史并告知老师。
5. 公开仓库任何人都可读取，更不能存放敏感数据；如按原课程要求改回私有，教师访问权限应通过协作者或团队最小授权。

## 8. 理解与责任边界

实现由编程智能体协助完成，关键行为由可读的单元测试和实际运行日志验证。测试证明虚构样例上的代码行为，不证明真实消息分类准确率、真实账号访问或学习能力。提交前，学习者应能解释分类优先级、内容指纹去重、画像置信度的启发式含义、学习者纠正优先级，以及云谷只读约束。
