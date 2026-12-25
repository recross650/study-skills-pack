# 运行证据说明

本目录包含虚构样例，以及明确标注的**脱敏真实云谷采集**。真实聊天、真实画像、账号姓名、登录票据和凭据不得进入本目录。日志图片若存在，是由实际运行日志渲染的**日志导出图，不是软件界面截图**。

## 功能证据

| 要求 | 文件 | 观察结果 |
|---|---|---|
| 自动化测试 | `tests.txt` | 7 项测试通过 |
| 索引改进前后 | `attention-before.json`、`attention-after.json` | 自愿讲座从 To do 改为 Take note |
| 同周重复运行 | `attention-repeat.txt` | 保存 5 条，跳过 5 条重复，无新增重复 |
| 来源首次入库 | `gbrain-first.txt`、`gbrain-store/` | 新建 2 条 Remember 笔记并保留来源 |
| 入库重复运行 | `gbrain-repeat.txt` | 新增 0 条，跳过 2 条重复 |
| 独立进程检索 | `new-chat-retrieval.txt` | 只输入查询词，返回 1 条及来源“物理群，老师消息” |
| 画像证据更新 | `profile-before-correction.json` | 状态“初步掌握”，置信度 0.55，标明仅 1 条证据 |
| 学习者纠正 | `profile-after-correction.json` | 状态改为“待复习”，保留日期、理由和证据历史 |
| 云谷成功处理 | `yungu-success.json` | fixture 模式只读返回 2 条虚构记录 |
| 云谷失败处理 | `yungu-failure.json` | `SOURCE_UNAVAILABLE`，记录为空，明确未修改数据 |
| 云谷真实只读采集 | `yungu-real-success.json` | 2026-12-25 从本人 task.yungu.org 任务页自动提取 4 项脱敏任务 |
| 三项自动运行 | `scheduled/summary.json` | 三项均按实际时间自动触发并成功 |

`verification-summary.json` 提供机器可读的关键结果。`images/` 中有改进前后、重复运行、独立检索和三项自动调度的日志导出图，均由实际日志渲染并明确标注为“非界面截图”。

## 不能由这些证据证明的事项

- 不能证明 15 周真实钉钉消息已处理或三周人工核对已完成。
- 不能证明真实 GBrain 服务的新对话检索已完成；当前是本地参考适配器的独立进程测试。
- 本人云谷真实采集已完成一次并有脱敏日志；真实界面截图尚未获取，不能用日志导出图冒称截图。
- 不能证明长期 Cron 已安装；当前是一次性本地调度器的真实自动运行，定时验证中的云谷任务仍使用 fixture。
