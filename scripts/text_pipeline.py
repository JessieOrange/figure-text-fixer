#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""text-fixer 的确定性辅助脚本（纯标准库）。

职责：由 correction_table + label_spec 机械组装改图提示，并做结构性核验
（修正表完整性、语言版本合规、提示逐字引用替换文字）。改图由模型调用生图模型完成。

子命令：
  prompt   由 correction_table + label_spec 组装改图提示
  verify   核验修正表完整性、语言版本、提示是否逐字包含替换文字
  assemble 组装 result.json
"""
import argparse
import json
import sys
from pathlib import Path


def _emit(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=2))


def _load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def cmd_prompt(args):
    table = _load(args.table)
    spec = _load(args.spec) if (args.spec and Path(args.spec).exists()) else {}
    lang = table.get("output_language", "zh")
    lines = []
    lines.append(f"修正图中文字标签，仅输出【{lang}】语言版本（不加、不删其它语言）。")
    lines.append("逐标签替换（替换文字逐字如下，含大小写/上下标/单位/符号，不得自行翻译或改写）：")
    for lb in table.get("labels", []):
        lines.append(f"- 把标签『{lb.get('original')}』替换为『{lb.get('corrected')}』"
                     f"（对象：{lb.get('object', '')}；修正：{', '.join(lb.get('issues_fixed', [])) or '准确文字'}）。")
    # 排版
    if spec:
        lines.append(f"排版：字号 {spec.get('font_size', 12)}pt，字体 {spec.get('font_family', '按输入要求')}；"
                     f"每行不超过 {spec.get('max_chars_per_line', 20)} 字符，"
                     f"{'允许换行' if spec.get('allow_wrap', True) else '不换行'}；"
                     f"文字位置避让：{', '.join(spec.get('avoid_overlap_with', [])) or '关键图形'}。")
    lines.append("约束：其余图形结构、颜色、线条、箭头/连线保持原样，不改动；不删除科学限定语。")
    lines.append("输出：可编辑 SVG，并导出 PNG 预览。")
    prompt = "\n".join(lines)
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out).write_text(prompt, encoding="utf-8")
    _emit({"status": "ok", "prompt": prompt})
    return 0


def cmd_verify(args):
    table = _load(args.table)
    problems = []
    lang = table.get("output_language")
    if lang not in ("zh", "en", "bilingual"):
        problems.append(f"output_language 非法: {lang}")
    for lb in table.get("labels", []):
        if not lb.get("original"):
            problems.append(f"标签 {lb.get('label_id')} 缺 original")
        if not lb.get("corrected"):
            problems.append(f"标签 {lb.get('label_id', '?')} 缺 corrected（未给准确替换文字）")
        if not lb.get("source"):
            problems.append(f"标签 {lb.get('label_id', '?')} 缺 source（替换文字来源应为 input）")
    # 提示引用检查
    if args.prompt and Path(args.prompt).exists():
        prompt = Path(args.prompt).read_text(encoding="utf-8")
        for lb in table.get("labels", []):
            if lb.get("corrected") and lb["corrected"] not in prompt:
                problems.append(f"提示未逐字包含替换文字『{lb['corrected']}』")
        if lang and f"【{lang}】" not in prompt:
            problems.append(f"提示未明确语言版本【{lang}】")
    _emit({"status": "ok", "problems": problems, "clean": not problems})
    return 0


def cmd_assemble(args):
    table = _load(args.table) if Path(args.table).exists() else {}
    verify = _load(args.verify) if (args.verify and Path(args.verify).exists()) else {}
    result = {
        "case_id": args.case_id or "unknown",
        "status": "success" if verify.get("clean") else "partial",
        "task_type": "figure_text_fix_bilingual_typesetting",
        "main_result": {"output_language": table.get("output_language"), "labels_corrected": len(table.get("labels", []))},
        "correction_table": table,
        "label_verification": verify,
        "uncertainty": [],
        "change_records": [],
    }
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    _emit({"status": "ok", "result_path": str(out / "result.json")})
    return 0


def main():
    p = argparse.ArgumentParser(description="text-fixer 辅助脚本")
    sub = p.add_subparsers(dest="cmd", required=True)
    pm = sub.add_parser("prompt"); pm.add_argument("--table", required=True); pm.add_argument("--spec"); pm.add_argument("--out"); pm.set_defaults(func=cmd_prompt)
    vf = sub.add_parser("verify"); vf.add_argument("--table", required=True); vf.add_argument("--prompt"); vf.set_defaults(func=cmd_verify)
    ab = sub.add_parser("assemble"); ab.add_argument("--case-id", required=True); ab.add_argument("--table"); ab.add_argument("--verify"); ab.add_argument("--out", required=True); ab.set_defaults(func=cmd_assemble)
    args = p.parse_args()
    try:
        return args.func(args)
    except Exception as exc:  # noqa: BLE001
        _emit({"status": "error", "error": f"{type(exc).__name__}: {exc}"})
        return 1


if __name__ == "__main__":
    sys.exit(main())
