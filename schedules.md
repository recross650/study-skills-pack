# 定时任务与真实运行证据

## 建议生产排程

以下是三项可独立运行的计划。时间为本地时区 Asia/Shanghai；真实使用时应替换输入路径，并确保输出不含私人信息。

| 动作 | 建议时间 | Cron | 产出 |
|---|---|---|---|
| 云谷课堂只读采集 | 每天 07:40 | `40 7 * * *` | 本人作业/课程 JSON，或结构化失败日志 |
| 钉钉每周注意力摘要 | 每周日 20:30 | `30 20 * * 0` | 当周 To do / Take note / Remember，每类最多 5 条 |
| GBrain Remember 更新 | 每周日 20:45 | `45 20 * * 0` | 新增长期笔记、来源索引与重复跳过统计 |

**状态：** 上述 Cron 是生产建议，尚未安装到用户系统；只有时间表不构成运行证据。下面的本地调度器验证才是实际自动触发记录。

## 已执行的自动调度验证

2026 年 12 月 25 日，先写入绝对时间计划，再由 `study_skills.scheduler` 自动等待并触发三项动作。没有人工逐条启动动作。所有输入均为虚构样例。

| 任务 | 计划时间（+08:00） | 实际启动（+08:00） | 完成时间（+08:00） | 状态与产出 | 日志 |
|---|---|---|---|---|---|
| `scheduled-yungu` | 12:33:35 | 12:33:35 | 12:33:35 | 成功；2 条虚构课程记录；只读 | `evidence/scheduled/scheduled-yungu.json` |
| `scheduled-attention` | 12:34:05 | 12:34:05 | 12:34:05 | 成功；保存 5 条索引事项 | `evidence/scheduled/scheduled-attention.json` |
| `scheduled-gbrain` | 12:34:35 | 12:34:35 | 12:34:35 | 成功；新增 2 条笔记，0 条重复 | `evidence/scheduled/scheduled-gbrain.json` |

汇总见 `evidence/scheduled/summary.json`，原始计划见 `evidence/runtime-schedule.json`，实际产出位于 `evidence/scheduled/`。

![三项自动调度日志导出图，非界面截图](evidence/images/scheduled-runs-log.png)

## 复现

```bash
python3 scripts/create-runtime-schedule.py
python3 -m study_skills.scheduler evidence/runtime-schedule.json
```

生成脚本以当前时间为基准，将三项任务分别安排在 45、75、105 秒后。调度器记录 `trigger: local_scheduler_automatic`、计划时间、实际开始/结束时间、动作状态和输出位置。

## 证据边界

- 这些日志证明调度器在真实时间点自动运行了代码，不是伪造时间戳。
- 云谷任务使用 fixture，因此不是本人云谷账号成功采集的证据。
- 钉钉任务使用虚构消息，因此不是 15 周真实摘要。
- 若要满足真实生产使用，还需配置本人授权的数据源、安装长期系统排程，并保留一次真实排程运行日志；不得提交真实隐私数据。
