from __future__ import annotations

import importlib.util
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
API_APP_PATH = PROJECT_ROOT / "api_03_extract_validate" / "app.py"


def _load_api_module():
    spec = importlib.util.spec_from_file_location("interface_project_07_api_app", API_APP_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module: {API_APP_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _prepare_protocol_dirs(tmp_path: Path) -> tuple[Path, Path]:
    source_dir = tmp_path / "source"
    target_dir = tmp_path / "target"
    source_dir.mkdir()
    target_dir.mkdir()
    (source_dir / "temp_sensor.xml").write_text(
        """<?xml version="1.0" encoding="utf-8"?>\n<NameSpace>\n  <Item name="temperature" defaultValue="0">12</Item>\n  <Item name="status" defaultValue="0">4</Item>\n</NameSpace>\n""",
        encoding="utf-8",
    )
    (target_dir / "temp_report.xml").write_text(
        """<?xml version="1.0" encoding="utf-8"?>\n<NameSpace>\n  <Item name="temperature_c" defaultValue="0">10</Item>\n  <Item name="alarm" defaultValue="0">6</Item>\n</NameSpace>\n""",
        encoding="utf-8",
    )
    return source_dir, target_dir


def test_protocol_generate_rules_returns_four_boolean_checks(tmp_path):
    module = _load_api_module()
    source_dir, target_dir = _prepare_protocol_dirs(tmp_path)

    module.generate_protocol_field_rules = lambda **_: {
        "generated_rules": [
            {
                "target_field": "TEMPERATURE_C",
                "source_fields": ["TEMP_SENSOR_temperature"],
                "source_bindings": [
                    {
                        "alias_name": "TEMP_SENSOR_temperature",
                        "protocol": "Temp_Sensor",
                        "message_code": "TEMP_SENSOR",
                        "actual_field": "temperature",
                        "display_field": "temperature",
                        "source_path": "temperature",
                    }
                ],
                "formula": "TEMPERATURE",
                "rule": "TEMP_SENSOR_temperature",
                "conversion_mode": "transcoding",
                "description": "温度直传",
                "message_bundle_id": "TEMP_SENSOR_to_TEMP_REPORT",
            }
        ],
        "normalized_rules": [
            {
                "target_field": "TEMPERATURE_C",
                "source_fields": ["TEMP_SENSOR_temperature"],
                "source_bindings": [
                    {
                        "alias_name": "TEMP_SENSOR_temperature",
                        "protocol": "Temp_Sensor",
                        "message_code": "TEMP_SENSOR",
                        "actual_field": "temperature",
                        "display_field": "temperature",
                        "source_path": "temperature",
                    }
                ],
                "formula": "TEMP_SENSOR_temperature",
                "rule": "TEMP_SENSOR_temperature",
                "conversion_mode": "transcoding",
                "description": "温度直传",
                "message_bundle_id": "TEMP_SENSOR_to_TEMP_REPORT",
            }
        ],
        "kg_writeback_payload": {},
        "summary": {"total_rules": 1},
        "raw_output": "mocked",
    }
    module.discover_message_bundle_candidates = lambda **_: [
        {
            "bundle_id": "TEMP_SENSOR_to_TEMP_REPORT",
            "source_messages": ["TEMP_SENSOR"],
            "target_message": "TEMP_REPORT",
            "selected": True,
        }
    ]
    module.build_bundle_generation_payload = lambda *_, **__: {
        "bundle_id": "TEMP_SENSOR_to_TEMP_REPORT",
        "source_specs": [{"message_code": "TEMP_SENSOR"}],
        "target_spec": {"protocol_name": "Temp_Report", "message_code": "TEMP_REPORT"},
        "source_protocol": {
            "name": "Temp_Sensor",
            "protocol_type": "Temp_Sensor",
            "message_code": "TEMP_SENSOR",
            "content": "source",
            "bundle_id": "TEMP_SENSOR_to_TEMP_REPORT",
        },
        "target_protocol": {
            "name": "Temp_Report",
            "protocol_type": "Temp_Report",
            "message_code": "TEMP_REPORT",
            "content": "target",
        },
        "source_message": {"TEMP_SENSOR_temperature": 0},
        "source_field_catalog": [
            {
                "field_name": "TEMP_SENSOR_temperature",
                "protocol": "Temp_Sensor",
                "message_code": "TEMP_SENSOR",
                "actual_field": "temperature",
                "display_field": "temperature",
                "source_path": "temperature",
                "sample_value": 0,
            }
        ],
        "required_target_fields": [
            {
                "protocol": "Temp_Report",
                "field_name": "temperature_c",
                "actual_field": "temperature_c",
                "path_parts": ["temperature_c"],
            }
        ],
    }

    client = module.app.test_client()
    response = client.post(
        "/api/knowledge/protocol_generate_rules",
        json={
            "source_protocol_dirs": [str(source_dir)],
            "target_protocol_dir": str(target_dir),
        },
    )

    assert response.status_code == 200
    payload = response.get_json()
    rules_json_path = payload["data"]["conversion_rules_json"]
    assert isinstance(rules_json_path, str)
    assert Path(rules_json_path).exists()
    saved_rules = json.loads(Path(rules_json_path).read_text(encoding="utf-8"))
    assert saved_rules["relations"][0]["relation_id"] == "TEMP_SENSOR_to_TEMP_REPORT"
    assert saved_rules["relations"][0]["target_protocol"] == "Temp_Report"
    assert saved_rules["relations"][0]["rules"][0]["target_field"] == "temperature_c"
    assert saved_rules["relations"][0]["rules"][0]["target_var"] == "Temp_Report_temperature_c"
    assert saved_rules["relations"][0]["rules"][0]["source_fields"] == ["temp_sensor_temperature"]
    assert payload["data"]["relations"][0]["relation_id"] == "TEMP_SENSOR_to_TEMP_REPORT"
    assert payload["data"]["summary"] == {
        "knowledge_graph_field_count": 0,
        "candidate_assisted_target_count": 0,
        "deterministic_field_count": 0,
        "converted_field_count": 0,
        "llm_converted_field_count": 0,
        "sub_message_relation_count": 1,
        "trained_doc_registry_hit": False,
        "trained_doc_registry_info": {},
        "selected_bundle_count": 1,
    }
    assert "_meta" not in payload["data"]
    assert payload["data"]["relations"][0]["relation_id"] == "TEMP_SENSOR_to_TEMP_REPORT"
    assert payload["data"]["validation_result"] == {
        "field_legality": True,
        "position_accuracy": True,
        "conversion_logic": True,
        "protocol_compliance": True,
    }


def test_displayize_rule_records_preserves_rule_alignment_for_writeback(tmp_path):
    module = _load_api_module()
    source_dir, target_dir = _prepare_protocol_dirs(tmp_path)

    protocol_dir = module._merge_protocol_dirs([str(source_dir)], str(target_dir))
    display_rules = module._displayize_rule_records(
        [
            {
                "concept_name": "温度",
                "source_fields": ["TEMP_SENSOR_temperature"],
                "source_bindings": [
                    {
                        "alias_name": "TEMP_SENSOR_temperature",
                        "protocol": "Temp_Sensor",
                        "message_code": "TEMP_SENSOR",
                        "actual_field": "temperature",
                        "display_field": "temperature",
                        "source_path": "temperature",
                    }
                ],
                "target_field": "TEMPERATURE_C",
                "target_actual_field": "temperature_c",
                "target_path": "temperature_c",
                "conversion_mode": "transcoding",
                "formula": "TEMP_SENSOR_temperature",
                "source": "llm_generated",
                "status": "candidate",
            },
            {
                "concept_name": "无效候选",
                "source_fields": [],
                "target_field": "STATUS",
                "conversion_mode": "transcoding",
                "formula": "0",
                "source": "llm_generated",
                "status": "candidate",
            },
        ],
        protocol_dir=protocol_dir,
        target_protocol_name="Temp_Report",
        source_protocol_name="Temp_Sensor",
    )

    assert len(display_rules) == 2
    assert display_rules[0]["target_field"] == "temperature_c"
    assert display_rules[0]["formula"] == "TEMP_SENSOR_temperature"
    assert display_rules[1]["target_field"] == "temperature_c"
    assert display_rules[1]["formula"] == "0"
