# 最小调用示例（示意，非正式案例结果）

## 1. 输入（示意）

原图纵轴标签写成 `concentratoin (ug/L)`（拼写+单位错误），案例要求输出中英双语版，替换文字为 `浓度 concentration (μg/L)`。

## 2. 调用

```bash
# 写 correction_table（逐字来自输入）与 label_spec
python scripts/text_pipeline.py prompt --table correction_table.json --spec label_spec.json --out prompt.txt
python scripts/text_pipeline.py verify --table correction_table.json --prompt prompt.txt
# 用 prompt.txt 调生图模型替换标签 → 输出 svg/png
python scripts/text_pipeline.py assemble --case-id demo --table correction_table.json --verify verify.json --out ./output
```

## 3. 示意输出（标为示例）

`prompt.txt` 固定写：仅输出【bilingual】版本、把 `concentratoin (ug/L)` 替换为 `浓度 concentration (μg/L)`、其余图形结构/颜色/连线保持原样、不删除科学限定语。

**注意**：以上为示意，用于说明接口与流程，不代表任何正式案例结果。
