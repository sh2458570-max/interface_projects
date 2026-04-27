from __future__ import annotations

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from shared.protocol_conversion.generator import (
    _build_deterministic_candidate_rules,
    _expand_generated_rules_to_target_instances,
    _build_kg_writeback_payload,
    _prune_ranked_source_candidates,
    _score_source_catalog_entry,
    _score_source_candidate,
    _validate_rule_semantic_alignment,
)


def test_kg_writeback_payload_assigns_default_confidence():
    payload = _build_kg_writeback_payload(
        generated_rules=[
            {
                "target_field": "威胁类型",
                "source_fields": ["威胁类型"],
                "conversion_mode": "transcoding",
                "formula_kind": "python_expr",
                "rule": "威胁类型",
                "source": "llm_generated",
                "status": "candidate",
            }
        ],
        source_protocol={"protocol_type": "K1.6", "message_code": "K1.6"},
        target_protocol={"protocol_type": "K1.7", "message_code": "K1.7"},
    )

    rules = payload["rules"]
    assert len(rules) == 1
    assert isinstance(rules[0]["confidence"], float)
    assert 0.0 < rules[0]["confidence"] <= 1.0


def test_control_field_cannot_map_to_business_field():
    target_spec = {
        "field_name": "威胁类型",
        "label": "威胁类型",
        "description": "业务字段",
        "path_parts": ["消息", "威胁类型"],
    }
    assert _score_source_candidate(target_spec, "FPI11") == 0.0

    valid, reason = _validate_rule_semantic_alignment(
        {
            "target_field": "威胁类型",
            "source_fields": ["FPI11"],
            "rule": "FPI11",
            "formula_kind": "python_expr",
        },
        target_spec_map={"威胁类型": target_spec},
        candidate_map={"威胁类型": {"FPI11"}},
    )

    assert valid is False
    assert "控制位字段" in str(reason)


def test_numbered_target_prefers_exact_numbered_source_candidate():
    target_spec = {
        "field_name": "经度1",
        "label": "经度1",
        "description": "循环目标经度1",
        "path_parts": ["循环1_1", "经度1"],
    }
    generic_source = {
        "field_name": "K1_6_经度",
        "display_field": "经度",
        "actual_field": "u5206u652f4_u7ecfu5ea6",
        "source_path": "分支4/经度",
    }
    exact_source = {
        "field_name": "K1_6_经度1",
        "display_field": "经度1",
        "actual_field": "u5206u652f8_u7ecfu5ea61",
        "source_path": "分支8/经度1",
    }

    generic_score = _score_source_catalog_entry(target_spec, generic_source)
    exact_score = _score_source_catalog_entry(target_spec, exact_source)

    assert exact_score > generic_score

    ranked = sorted(
        [
            {**generic_source, "score": generic_score},
            {**exact_source, "score": exact_score},
        ],
        key=lambda item: (-float(item["score"]), item["field_name"]),
    )
    pruned = _prune_ranked_source_candidates(target_spec, ranked, top_k=2)
    assert len(pruned) == 1
    assert pruned[0]["field_name"] == "K1_6_经度1"


def test_deterministic_rule_builder_generates_direct_rule_for_exact_match():
    tasks = [
        {
            "field_name": "经度1",
            "label": "经度1",
            "description": "循环目标经度1",
            "path_parts": ["循环1_1", "经度1"],
            "candidate_source_fields": [
                {
                    "field_name": "K1_6_经度1",
                    "display_field": "经度1",
                    "actual_field": "u5206u652f8_u7ecfu5ea61",
                    "source_path": "分支8/经度1",
                    "score": 118.0,
                }
            ],
        }
    ]

    rules = _build_deterministic_candidate_rules(tasks)
    assert len(rules) == 1
    assert rules[0]["target_field"] == "经度1"
    assert rules[0]["source_fields"] == ["K1_6_经度1"]
    assert rules[0]["rule"] == "K1_6_经度1"
    assert rules[0]["source"] == "deterministic_match"


def test_deterministic_rule_builder_accepts_semantic_single_candidate_match():
    tasks = [
        {
            "field_name": "高度1",
            "label": "高度1",
            "description": "循环目标高度1",
            "path_parts": ["循环1_1", "高度1"],
            "candidate_source_fields": [
                {
                    "field_name": "K1_6_高程1",
                    "display_field": "高程1",
                    "actual_field": "u5206u652f8_u5206u652f9_u9ad8u7a0b1",
                    "source_path": "分支8/分支9/高程1",
                    "score": 77.3333,
                }
            ],
        },
        {
            "field_name": "数量",
            "label": "数量",
            "description": "目标数量",
            "path_parts": ["数量"],
            "candidate_source_fields": [
                {
                    "field_name": "K1_6_目标数量",
                    "display_field": "目标数量",
                    "actual_field": "u5206u652f3_u76eeu6807u6570u91cf",
                    "source_path": "分支3/目标数量",
                    "score": 75.3333,
                }
            ],
        },
    ]

    rules = _build_deterministic_candidate_rules(tasks)
    assert [rule["target_field"] for rule in rules] == ["高度1", "数量"]
    assert [rule["source_fields"][0] for rule in rules] == ["K1_6_高程1", "K1_6_目标数量"]


def test_expand_generated_rules_reuses_loop_formula_for_all_instances():
    generated_rules = [
        {
            "target_field": "经度1",
            "source_fields": ["K1_6_经度1"],
            "conversion_mode": "transcoding",
            "formula_kind": "python_expr",
            "rule": "K1_6_经度1",
        }
    ]
    required_target_fields = [
        {
            "field_name": "经度1",
            "actual_field": "loop_1_lon_1",
            "target_path": "循环1_1/经度1",
        },
        {
            "field_name": "经度1",
            "actual_field": "loop_1_lon_2",
            "target_path": "循环1_2/经度1",
        },
    ]

    expanded = _expand_generated_rules_to_target_instances(generated_rules, required_target_fields)
    assert len(expanded) == 2
    assert {item["target_actual_field"] for item in expanded} == {"loop_1_lon_1", "loop_1_lon_2"}
    assert {item["rule"] for item in expanded} == {"K1_6_经度1"}
