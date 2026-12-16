# figure-text-fixer — 科研图文字修正与中英双语排版 Skill

一个指导 AI 调用生图模型修正科研图文字标签、完成中英双语排版的 Skill：修正表写一次、逐标签引用，
文字逐字来自给定对照表（不自行翻译），语言版本严格照要求，非目标图形保持原样。

## 核心特性

- **文字逐字对齐输入**：修正表每个标签的替换文字来自给定对照表，不翻译不改写。
- **语言版本严格**：只输出案例要求的版本，不因提示语言擅自改版本。
- **排版清楚**：换行/字号/位置/避让规则，防重叠拥挤遮挡。
- **非目标不动**：图形结构、颜色、连线、箭头保持原样；不删科学限定语。
- **确定性拼装 + 核验**：`prompt` 逐字拼进替换文字，`verify` 检查完整性与语言版本合规。

## 目录

```
SKILL.md                        工作流与硬约束
scripts/text_pipeline.py        prompt/verify/assemble
templates/correction_table.json 修正表模板
templates/label_spec.json       排版规格模板
references/text_rules.md        准确/语言/排版/保留规则
examples/minimal_example.md     最小调用示例（示意）
```

## 依赖

- 无第三方 Python 依赖（纯标准库）；改图由平台生图模型完成。

## 调用方式

Agent 按 `SKILL.md` 的 Phase 执行：读题核对 → 写 correction_table + label_spec → 逐标签 prompt → 生图 → verify → 输出。

## 适用与限制

- **适用**：科研图文字标签修正（拼写/符号/单位）、中/英/双语排版。
- **不适用**：自行决定术语翻译、"顶刊风格"美化（题面明确排除）。
- **限制**：以输入给定的替换文字与对照表为准，缺失不猜测；长标签只能换行/缩字号，不删限定语。
