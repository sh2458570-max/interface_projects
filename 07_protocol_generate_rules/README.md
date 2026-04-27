# 07 protocol_generate_rules

主接口：

- `POST /api/knowledge/protocol_generate_rules`
- `POST /api/knowledge/protocol_rules/manual_writeback`

## 上下游

- 上游：`04_semantic_chunk`、`06_extract_validate_qa`
- 下游：`08_code_generation`、`10_rule_evaluate`

## 启动

```bash
python app.py
```

默认端口：`6107`

## 接口 7 返回重点

- `conversion_rules_json`：已落盘规则文件路径。
- `relations`：按转换关系分组后的最终规则输出；每个关系下直接携带本关系全部 `rules`。
- `relations[].rules[]`：精简规则项，仅保留 `source_fields`、`source_vars`、`target_field`、`target_var`、`formula`。
- `kg_writeback_payload.rules`：人工审核通过后可写回知识图谱的候选规则。

其中 `relations[].relation_id` 的格式通常为：

- `J1.0_K1.1_to_X2.3`

## 说明

- 当前链路为 LLM-first：知识图谱命中可直接复用；其余字段由候选召回 + 文档证据 + LLM 最终生成。
- 候选字段只作为召回和排序线索，不直接作为最终规则输出。
- `protocol_rules/manual_writeback` 用于前端人工审核后，将确认通过的规则直接写回知识图谱；服务端会统一写为 `approved/manual_review`。
- 统一接口说明见仓库根目录 `接口文档.md`。
