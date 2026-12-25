# GBrain Ingestion / GBrain 信息采集

## 何时使用

注意力索引产生 Remember 事项后，把仍有长期价值的内容保存为可追溯笔记，并防止重复入库。仓库提供本地文件参考适配器；2026 年 12 月 25 日另在主机真实 GBrain CLI 中写入一条脱敏 Remember，并完成新对话 recall 验证。

## 输入

注意力索引输出的 JSON，至少包含 `remember` 列表；每项含 `id`、`date`、`source`、`summary`、`reason`。输入必须已经脱敏。真实 GBrain 检索只需要查询词和必要的命令路径，不需要粘贴笔记。

## 步骤

1. 仅选择 Remember 列表，不保存聊天原文。
2. 使用条目 ID 或“日期 + 来源 + 摘要”生成指纹。
3. 查询 `index.json`；已存在则跳过，不存在则写入 `notes/` Markdown 笔记。
4. 笔记和索引同时保留日期、来源类别、摘要和保存理由。
5. 检索时在索引中匹配查询词并返回来源，无需原始对话。
6. 使用真实 GBrain 时执行 `recall <项目> --grep <查询词> --json`，记录实际返回的 Remember、来源和可见性；若默认 PATH 找不到命令，只补充命令路径，不用旧会话或仓库证据代替检索。

## 输出

- `notes/*.md`：带来源元数据的长期笔记。
- `index.json`：指纹到笔记路径、日期、来源和摘要的映射。
- 运行结果：新建路径、重复跳过 ID、笔记总数。
- 真实新对话证据：`evidence/gbrain-real-new-chat.json` 与裁剪后的真实界面截图。

## 如何测试

```bash
python3 -m study_skills.cli ingest --attention evidence/attention-after.json --store evidence/gbrain-store
python3 -m study_skills.cli ingest --attention evidence/attention-after.json --store evidence/gbrain-store
python3 -m study_skills.cli retrieve --store evidence/gbrain-store --query 单位
python3 -m unittest tests.test_all.GBrainTests -v
```

第一次创建 2 条，第二次创建 0 条；独立进程查询“单位”返回“物理群，老师消息”。

真实 GBrain 新对话测试于 2026 年 12 月 25 日完成。新对话未粘贴笔记；首次旧会话回答不计为通过，默认 PATH 找不到命令后，仅补充命令路径与查询词。真实 recall 返回 Remember“2026-12-25 已通过 task.yungu.org 完成一次只读采集，保存 4 项脱敏任务记录”，并给出来源“task.yungu.org 学生任务页，只读 DOM 采集，2026-12-25；evidence/yungu-real-success.json”。返回 ID 68（`private`）与 69（`world`），内容相同。

## 已知局限

- 本地适配器不等于真实 GBrain 服务；真实 CLI 新对话测试已通过，但默认 PATH 未配置时需要提供命令路径。
- 简单关键词检索不支持语义排序；中文查询需使用与笔记一致的词。
- 文件写入不是跨进程事务，多个写入进程同时运行可能竞争；使用时应单写者或增加锁。
- 真实 GBrain 项目页未创建；私有重复项 68 的清理请求仍在旧写入队列中待处理，未操作锁或重复提交。
- 人工删除笔记后也应同步清理索引，否则会产生失效链接。
