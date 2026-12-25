# Yungu Classroom Collection / 云谷课堂信息获取

## 何时使用

只读获取本人云谷课堂作业或课程信息，并输出结构化成功结果或清晰失败原因。当前提供虚构 fixture 和通用 HTTPS GET 适配器；不包含平台专用登录自动化，也不会提交作业或修改课程数据。

## 输入

- 测试：`examples/yungu-records.json`。
- 真实模式：环境变量 `YUNGU_BASE_URL` 必须是本人有权访问的 HTTPS 只读 JSON 接口；可选 `YUNGU_TOKEN` 只存在于环境变量中。接口应返回记录数组，或含 `records` 数组的对象。
- 已登录浏览器：打开 `https://task.yungu.org/umiTask#/task`，运行 `scripts/extract-yungu-dom.js` 中的只读 DOM 提取脚本。只保留任务卡片中的课程、标题、日期和状态。
- 禁止把密码、Cookie、令牌、登录票据或未经脱敏的真实返回数据写入仓库。

## 步骤

1. Fixture 模式读取虚构记录；`--simulate-failure` 演示来源不可用。
2. HTTPS 模式先校验 URL 协议和主机，再构造 `Accept: application/json` 的 GET 请求，20 秒超时。
3. 如配置令牌，仅在内存中添加 Authorization 请求头。
4. 将返回规范化为 `records`，写入 `status: success`。
5. 任何配置、网络或解析失败都输出 `status: failed`、错误类别和安全说明，不记录 URL、响应正文、请求头或凭据。
6. 浏览器 DOM 模式仅读取当前可见任务卡片，不点击任务、不填写表单、不提交；2026 年 12 月 25 日已用此方式完成一次真实采集，证据为 `evidence/yungu-real-success.json`。

## 输出

JSON 包含 `status`、`mode`、`read_only: true`、`collected_at`、来源说明、记录数组；失败时另有 `error.code` 和可操作的 `error.message`。

## 如何测试

```bash
python3 -m study_skills.cli collect --fixture examples/yungu-records.json --output evidence/yungu-success.json
python3 -m study_skills.cli collect --fixture examples/yungu-records.json --simulate-failure --output evidence/yungu-failure.json
python3 -m unittest tests.test_all.YunguTests -v
```

成功样例返回 2 条虚构记录；失败样例返回 `SOURCE_UNAVAILABLE` 且记录为空。真实模式仅在配置本人只读接口后运行：

```bash
export YUNGU_BASE_URL='https://your-read-only-endpoint.example/records'
export YUNGU_TOKEN='replace-in-shell-only'
python3 -m study_skills.cli collect --output "$PWD/real-data/yungu.json"
```

## 已知局限

- 虚构 fixture 的成功不是本人账号证据；真实证据来自 2026 年 12 月 25 日的 task.yungu.org 只读 DOM 采集，与 fixture 分开保存。
- DOM 选择器依赖当前任务页结构，平台改版后需要重新核对；它只读取当前页，不自动翻页或抓取归档。
- 通用适配器假定 JSON 记录结构，不处理验证码、扫码登录、复杂分页或平台专有字段。
- 代码只允许 GET，但服务端是否真正只读仍取决于接口权限；应使用最小权限账号或令牌。
- 当前失败信息为安全起见做了简化，详细调试应在本地安全环境进行，不把敏感响应写入日志。
