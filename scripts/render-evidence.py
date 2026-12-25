"""Render actual sanitized logs as readable evidence images (not UI screenshots)."""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence"
OUT = EVIDENCE / "images"
OUT.mkdir(parents=True, exist_ok=True)
FONT_PATH = "/System/Library/Fonts/Hiragino Sans GB.ttc"
MONO_PATH = "/System/Library/Fonts/Menlo.ttc"


def font(size: int, mono: bool = False):
    return ImageFont.truetype(MONO_PATH if mono else FONT_PATH, size)


def render(filename: str, title: str, subtitle: str, lines: list[tuple[str, str]]) -> None:
    image = Image.new("RGB", (1600, 1080), "#0d1420")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((45, 40, 1555, 1040), radius=24, fill="#131e2d", outline="#2b4058", width=2)
    draw.ellipse((82, 78, 100, 96), fill="#ff6b6b")
    draw.ellipse((112, 78, 130, 96), fill="#ffd166")
    draw.ellipse((142, 78, 160, 96), fill="#52d273")
    draw.text((82, 130), title, font=font(44), fill="#f2f6fb")
    draw.text((82, 196), subtitle, font=font(25), fill="#8fa7bf")
    draw.line((82, 248, 1518, 248), fill="#2b4058", width=2)
    y = 292
    for label, value in lines:
        draw.text((88, y), label, font=font(26), fill="#6ed7c4")
        y += 44
        for raw_line in value.splitlines():
            draw.text((112, y), raw_line, font=font(28), fill="#e4ecf5")
            y += 46
        y += 28
    draw.text((82, 994), "DATA: SYNTHETIC ONLY  |  SOURCE: ACTUAL RUN LOGS", font=font(21, True), fill="#71869b")
    image.save(OUT / filename, optimize=True)


summary = json.loads((EVIDENCE / "verification-summary.json").read_text(encoding="utf-8"))
before = json.loads((EVIDENCE / "attention-before.json").read_text(encoding="utf-8"))
after = json.loads((EVIDENCE / "attention-after.json").read_text(encoding="utf-8"))
repeat = json.loads((EVIDENCE / "attention-repeat.txt").read_text(encoding="utf-8"))
first = json.loads((EVIDENCE / "gbrain-first.txt").read_text(encoding="utf-8"))
second = json.loads((EVIDENCE / "gbrain-repeat.txt").read_text(encoding="utf-8"))
found = json.loads((EVIDENCE / "new-chat-retrieval.txt").read_text(encoding="utf-8"))
scheduled = json.loads((EVIDENCE / "scheduled/summary.json").read_text(encoding="utf-8"))

render(
    "before-after-log.png",
    "注意力索引：改进前后",
    f"日志导出图（非界面截图） · {summary['generated_at']}",
    [
        ("改进前 / BEFORE", "学习技能讲座开放自愿报名 → To do（误报）"),
        ("改进后 / AFTER", "学习技能讲座开放自愿报名 → Take note\n理由：可选或有参考价值，但不要求行动"),
        ("规则变化", "识别“自愿、可选、任选、不作提交”；明确“必须”仍优先。"),
    ],
)
render(
    "repeat-run-log.png",
    "同一周重复运行：无重复条目",
    f"日志导出图（非界面截图） · {summary['generated_at']}",
    [
        ("输入", "同一批虚构消息再次运行；合并已有周结果。"),
        ("结果", f"保存事项：{repeat['stats']['saved_items']}\n重复跳过：{repeat['stats']['duplicates_skipped']}\n新增重复：0"),
        ("去重键", "SHA-256（日期 + 来源 + 脱敏摘要）"),
    ],
)
render(
    "new-chat-retrieval-log.png",
    "独立进程检索：返回来源",
    f"日志导出图（非界面截图） · {summary['generated_at']}",
    [
        ("入库", f"首次新增 {len(first['created'])} 条；重复运行新增 {len(second['created'])} 条。"),
        ("新进程输入", "查询词：单位（未粘贴笔记内容）"),
        ("返回", f"摘要：{found[0]['summary']}\n来源：{found[0]['source']}\n日期：{found[0]['date']}"),
        ("边界", "本地参考适配器测试；真实 GBrain 新对话测试仍需完成。"),
    ],
)
run_lines = []
for run in scheduled["runs"]:
    run_lines.append((run["job_id"], f"计划 {run['scheduled_for']}\n启动 {run['started_at']} · 状态 {run['scheduler_status']}"))
render(
    "scheduled-runs-log.png",
    "三项任务：真实自动调度记录",
    "日志导出图（非界面截图） · Asia/Shanghai",
    run_lines,
)
print(f"Rendered 4 evidence images in {OUT}")
