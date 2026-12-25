# GBrain Ingestion / GBrain 信息采集

## 何时使用

注意力索引产生 Remember 事项后，把仍有长期价值的内容保存为可追溯笔记，并防止重复入库。当前仓库提供本地文件参考适配器；真实 GBrain 服务需要另接只写本人笔记的适配器。

## 输入

注意力索引输出的 JSON，至少包含 `remember` 列表；每项含 `id`、`date`、`source`、`summary`、`reason`。输入必须已经脱敏。

## 步骤

1. 仅选择 Remember 列表，不保存聊天原文。
2. 使用条目 ID 或“日期 + 来源 + 摘要”生成指纹。
3. 查询 `index.json`；已存在则跳过，不存在则写入 `notes/` Markdown 笔记。
4. 笔记和索引同时保留日期、来源类别、摘要和保存理由。
5. 检索时在索引中匹配查询词并返回来源，无需原始对话。

## 输出

- `notes/*.md`：带来源元数据的长期笔记。
- `index.json`：指纹到笔记路径、日期、来源和摘要的映射。
- 运行结果：新建路径、重复跳过 ID、笔记总数。

## 如何测试

```bash
python3 -m study_skills.cli ingest --attention evidence/attention-after.json --store evidence/gbrain-store
python3 -m study_skills.cli ingest --attention evidence/attention-after.json --store evidence/gbrain-store
python3 -m study_skills.cli retrieve --store evidence/gbrain-store --query 单位
python3 -m unittest tests.test_all.GBrainTests -v
```

第一次创建 2 条，第二次创建 0 条；独立进程查询“单位”返回“物理群，老师消息”。

## 已知局限

- 本地适配器不等于真实 GBrain 服务，真实新对话检索仍需另行验证。
- 简单关键词检索不支持语义排序；中文查询需使用与笔记一致的词。
- 文件写入不是跨进程事务，多个写入进程同时运行可能竞争；使用时应单写者或增加锁。
- 人工删除笔记后也应同步清理索引，否则会产生失效链接。
