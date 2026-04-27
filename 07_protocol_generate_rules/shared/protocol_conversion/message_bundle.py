"""Message-bundle discovery and bundle-scoped generation helpers."""

from __future__ import annotations

import itertools
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

ROOT_DIR = Path(__file__).resolve().parents[2]
PROJECT_GENERATOR_ROOT = ROOT_DIR / "code_generate"
if str(PROJECT_GENERATOR_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_GENERATOR_ROOT))

from project_generator.xml_parser import load_protocols  # type: ignore

from .knowledge_base import ProtocolConversionKnowledgeBase


_NON_IDENTIFIER_RE = re.compile(r"[^0-9A-Za-z_\u4E00-\u9FFF]+")
_MULTI_UNDERSCORE_RE = re.compile(r"_+")


def _resolve_protocol_dirs(path_like: Any, field_name: str) -> List[Path]:
    if isinstance(path_like, (list, tuple)):
        raw_values = list(path_like)
    else:
        raw_values = [path_like]
    directories: List[Path] = []
    for index, raw_value in enumerate(raw_values):
        text = str(raw_value or "").strip()
        if not text:
            raise ValueError(f"{field_name}[{index}] 不能为空")
        directory = Path(text).expanduser().resolve()
        if not directory.exists() or not directory.is_dir():
            raise ValueError(f"{field_name}[{index}] 不存在: {directory}")
        directories.append(directory)
    return directories


def _safe_identifier(*parts: str) -> str:
    raw = "_".join(str(part or "").strip() for part in parts if str(part or "").strip())
    cleaned = _MULTI_UNDERSCORE_RE.sub("_", _NON_IDENTIFIER_RE.sub("_", raw)).strip("_")
    if not cleaned:
        cleaned = "field"
    if cleaned[0].isdigit():
        cleaned = f"f_{cleaned}"
    return cleaned


def _message_code_from_path(path: Path) -> str:
    stem = str(path.stem or "").strip()
    if not stem:
        return "UNKNOWN"
    return stem.replace("_", ".").upper()


def _split_text_tokens(*values: Any) -> List[str]:
    tokens: List[str] = []
    for value in values:
        text = str(value or "").strip()
        if not text:
            continue
        text = text.upper()
        text = re.sub(r"([A-Z])([0-9])", r"\1 \2", text)
        text = re.sub(r"([0-9])([A-Z])", r"\1 \2", text)
        pieces = [item for item in re.split(r"[^0-9A-Z\u4E00-\u9FFF]+", text) if item]
        for piece in pieces:
            if re.fullmatch(r"U[0-9A-F]{4,}", piece):
                continue
            tokens.append(piece)
    return tokens


def _field_similarity(target_field: Dict[str, Any], source_field: Dict[str, Any]) -> float:
    target_text = " ".join(
        [
            str(target_field.get("field_name") or ""),
            str(target_field.get("label") or ""),
            str(target_field.get("path") or ""),
        ]
    ).strip()
    source_text = " ".join(
        [
            str(source_field.get("field_name") or ""),
            str(source_field.get("label") or ""),
            str(source_field.get("path") or ""),
        ]
    ).strip()
    if not target_text or not source_text:
        return 0.0
    target_tokens = set(_split_text_tokens(target_text))
    source_tokens = set(_split_text_tokens(source_text))
    overlap = target_tokens & source_tokens
    ratio = SequenceMatcher(a=target_text.upper(), b=source_text.upper()).ratio()
    score = ratio * 45.0 + len(overlap) * 14.0
    if target_tokens and source_tokens and target_tokens == source_tokens:
        score += 20.0
    if overlap and str(target_field.get("label") or "").strip() == str(source_field.get("label") or "").strip():
        score += 18.0
    return round(score, 4)


def _sample_source_message(fields: Iterable[Dict[str, Any]]) -> Dict[str, Any]:
    sample: Dict[str, Any] = {}
    for field in fields:
        display_name = str(field.get("field_name") or "").strip()
        if not display_name or display_name in sample:
            continue
        sample[display_name] = field.get("default_value")
    return sample


def resolve_protocol_message_specs(path_like: Any, field_name: str) -> List[Dict[str, Any]]:
    message_specs: List[Dict[str, Any]] = []
    for directory in _resolve_protocol_dirs(path_like, field_name):
        for protocol in load_protocols(directory):
            source_path = Path(protocol.source_path).resolve()
            content = source_path.read_text(encoding="utf-8-sig")
            fields: List[Dict[str, Any]] = []
            for field in protocol.fields:
                actual_field = str(field.cpp_name or field.label or "").strip()
                display_field = str(field.label or actual_field or "").strip()
                path_parts = [str(part).strip() for part in (field.path_parts or ()) if str(part).strip()]
                fields.append(
                    {
                        "field_name": display_field,
                        "actual_field": actual_field,
                        "label": display_field,
                        "path": "/".join(path_parts) or None,
                        "path_parts": path_parts,
                        "bit_length": field.bit_length,
                        "default_value": field.default_value,
                    }
                )
            message_specs.append(
                {
                    "protocol_name": protocol.type_name,
                    "protocol_type": protocol.type_name,
                    "message_code": _message_code_from_path(source_path),
                    "directory": str(directory),
                    "source_path": str(source_path),
                    "content": content,
                    "fields": fields,
                    "source_message": _sample_source_message(fields),
                }
            )
    return message_specs


def _message_protocol_payload(spec: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "name": spec.get("protocol_name"),
        "protocol_type": spec.get("protocol_type"),
        "message_code": spec.get("message_code"),
        "content": spec.get("content"),
    }


def _collect_trained_doc_evidence(
    provider: Any,
    source_specs: Sequence[Dict[str, Any]],
    target_spec: Dict[str, Any],
) -> Dict[str, Any]:
    snippets: List[Dict[str, Any]] = []
    reasons: List[str] = []
    statuses: List[str] = []
    for spec in source_specs:
        result = provider.collect_evidence(
            source_protocol=_message_protocol_payload(spec),
            target_protocol={
                **_message_protocol_payload(target_spec),
                "required_target_fields": [field.get("field_name") for field in target_spec.get("fields") or []],
            },
            source_message=spec.get("source_message"),
        )
        if not isinstance(result, dict):
            continue
        statuses.append(str(result.get("status") or "").strip().lower())
        reason = str(result.get("reason") or "").strip()
        if reason:
            reasons.append(reason)
        for item in result.get("evidence_snippets") or []:
            if isinstance(item, dict):
                snippets.append(dict(item))
    deduped: List[Dict[str, Any]] = []
    seen = set()
    for snippet in snippets:
        signature = (
            str(snippet.get("role") or ""),
            str(snippet.get("query") or ""),
            str(snippet.get("title") or ""),
            str(snippet.get("content") or ""),
        )
        if signature in seen:
            continue
        seen.add(signature)
        deduped.append(snippet)
    status = "used" if deduped else ("unavailable" if "unavailable" in statuses else "miss")
    return {
        "status": status,
        "reason": "; ".join(sorted(set(reasons))) or None,
        "evidence_snippets": deduped[:8],
        "evidence_snippet_count": len(deduped[:8]),
    }


def _match_message_pair(
    source_spec: Dict[str, Any],
    target_spec: Dict[str, Any],
    trained_doc_provider: Optional[Any] = None,
) -> Dict[str, Any]:
    target_matches: List[Dict[str, Any]] = []
    for target_field in target_spec.get("fields") or []:
        best_source = None
        best_score = 0.0
        for source_field in source_spec.get("fields") or []:
            score = _field_similarity(target_field, source_field)
            if score <= best_score:
                continue
            best_score = score
            best_source = source_field
        if best_source and best_score >= 36.0:
            target_matches.append(
                {
                    "target_field": target_field.get("field_name"),
                    "target_actual_field": target_field.get("actual_field"),
                    "target_path": target_field.get("path"),
                    "source_field": best_source.get("field_name"),
                    "source_actual_field": best_source.get("actual_field"),
                    "source_path": best_source.get("path"),
                    "source_message": source_spec.get("message_code"),
                    "source_protocol": source_spec.get("protocol_name"),
                    "score": best_score,
                }
            )
    evidence = (
        _collect_trained_doc_evidence(trained_doc_provider, [source_spec], target_spec)
        if trained_doc_provider is not None
        else {"status": "disabled", "evidence_snippet_count": 0, "evidence_snippets": []}
    )
    return {
        "source_spec": source_spec,
        "source_message": source_spec.get("message_code"),
        "target_message": target_spec.get("message_code"),
        "target_matches": target_matches,
        "matched_target_fields": {str(item.get("target_field") or "") for item in target_matches if item.get("target_field")},
        "field_match_count": len(target_matches),
        "evidence": evidence,
    }


def _candidate_score(
    matched_target_fields: int,
    total_target_fields: int,
    knowledge_graph_rule_count: int,
    evidence_count: int,
    source_count: int,
) -> float:
    coverage = (float(matched_target_fields) / float(total_target_fields)) if total_target_fields else 0.0
    score = matched_target_fields * 14.0 + coverage * 40.0 + knowledge_graph_rule_count * 20.0 + min(evidence_count, 8) * 2.5
    if source_count > 1:
        score += 8.0
    return round(score, 4)


def _bundle_reason(
    source_messages: Sequence[str],
    target_message: str,
    matched_target_fields: int,
    knowledge_graph_rule_count: int,
    evidence_count: int,
) -> str:
    return (
        f"{'_'.join(source_messages)} 可覆盖 {target_message} 的 {matched_target_fields} 个目标字段，"
        f"知识图谱命中 {knowledge_graph_rule_count} 条，训练文档证据 {evidence_count} 条。"
    )


def _load_bundle_graph_hits(
    source_specs: Sequence[Dict[str, Any]],
    target_spec: Dict[str, Any],
) -> Tuple[int, List[str]]:
    hit_fields: set[str] = set()
    source_labels: List[str] = []
    for spec in source_specs:
        protocol_type = str(spec.get("protocol_type") or "").strip()
        if not protocol_type:
            continue
        knowledge_base = ProtocolConversionKnowledgeBase.load(protocol_type)
        graph_rules = knowledge_base.find_rules_for_source_fields(
            source_fields=[
                str(field.get("field_name") or "")
                for field in (spec.get("fields") or [])
                if str(field.get("field_name") or "").strip()
            ],
            message_code=spec.get("message_code"),
            target_protocol_type=target_spec.get("protocol_type"),
            target_message_code=target_spec.get("message_code"),
            target_fields=[
                str(field.get("field_name") or "")
                for field in (target_spec.get("fields") or [])
                if str(field.get("field_name") or "").strip()
            ],
        )
        for rule in graph_rules:
            target_field = str(getattr(rule, "target_field", "") or "").strip().upper()
            if target_field:
                hit_fields.add(target_field)
        if graph_rules:
            source_labels.append(str(spec.get("message_code") or spec.get("protocol_name") or ""))
    return len(hit_fields), source_labels


def _build_bundle_candidate(
    source_specs: Sequence[Dict[str, Any]],
    target_spec: Dict[str, Any],
    pair_matches: Sequence[Dict[str, Any]],
) -> Dict[str, Any]:
    target_fields = list(target_spec.get("fields") or [])
    matched_fields = sorted(
        {
            str(field_name).strip()
            for pair in pair_matches
            for field_name in (pair.get("matched_target_fields") or set())
            if str(field_name).strip()
        }
    )
    target_field_matches: List[Dict[str, Any]] = []
    for pair in pair_matches:
        for match in pair.get("target_matches") or []:
            if not isinstance(match, dict):
                continue
            target_field_matches.append(
                {
                    "target_field": str(match.get("target_field") or "").strip() or None,
                    "target_actual_field": str(match.get("target_actual_field") or "").strip() or None,
                    "target_path": str(match.get("target_path") or "").strip() or None,
                    "source_field": str(match.get("source_field") or "").strip() or None,
                    "source_actual_field": str(match.get("source_actual_field") or "").strip() or None,
                    "source_path": str(match.get("source_path") or "").strip() or None,
                    "source_message": str(match.get("source_message") or "").strip() or None,
                    "source_protocol": str(match.get("source_protocol") or "").strip() or None,
                    "score": round(float(match.get("score") or 0.0), 4),
                }
            )
    target_field_matches.sort(
        key=lambda item: (
            str(item.get("target_field") or ""),
            -float(item.get("score") or 0.0),
            str(item.get("source_message") or ""),
            str(item.get("source_field") or ""),
        )
    )
    graph_hit_count, graph_sources = _load_bundle_graph_hits(source_specs, target_spec)
    evidence_count = sum(int((pair.get("evidence") or {}).get("evidence_snippet_count") or 0) for pair in pair_matches)
    source_messages = [str(spec.get("message_code") or "").strip() for spec in source_specs if str(spec.get("message_code") or "").strip()]
    bundle_id = f"{'_'.join(source_messages)}_to_{str(target_spec.get('message_code') or 'UNKNOWN').strip()}"
    score = _candidate_score(
        matched_target_fields=len(matched_fields),
        total_target_fields=len(target_fields),
        knowledge_graph_rule_count=graph_hit_count,
        evidence_count=evidence_count,
        source_count=len(source_specs),
    )
    evidence_sources = ["xml"]
    if graph_hit_count:
        evidence_sources.insert(0, "knowledge_graph")
    if evidence_count:
        evidence_sources.insert(1 if graph_hit_count else 0, "trained_docs")
    return {
        "bundle_id": bundle_id,
        "source_messages": source_messages,
        "source_protocols": [str(spec.get("protocol_name") or "").strip() for spec in source_specs],
        "target_message": str(target_spec.get("message_code") or "").strip(),
        "target_protocol": str(target_spec.get("protocol_name") or "").strip(),
        "score": score,
        "matched_target_field_count": len(matched_fields),
        "total_target_field_count": len(target_fields),
        "matched_target_fields": matched_fields,
        "target_field_matches": target_field_matches,
        "knowledge_graph_rule_count": graph_hit_count,
        "knowledge_graph_sources": graph_sources,
        "trained_doc_evidence_count": evidence_count,
        "evidence_sources": evidence_sources,
        "reason": _bundle_reason(
            source_messages=source_messages,
            target_message=str(target_spec.get("message_code") or "").strip(),
            matched_target_fields=len(matched_fields),
            knowledge_graph_rule_count=graph_hit_count,
            evidence_count=evidence_count,
        ),
    }


def discover_message_bundle_candidates(
    source_message_specs: Sequence[Dict[str, Any]],
    target_message_specs: Sequence[Dict[str, Any]],
    trained_doc_provider: Optional[Any] = None,
) -> List[Dict[str, Any]]:
    candidates: List[Dict[str, Any]] = []
    for target_spec in target_message_specs:
        pair_results = [
            _match_message_pair(source_spec, target_spec, trained_doc_provider=trained_doc_provider)
            for source_spec in source_message_specs
        ]
        pair_results = [item for item in pair_results if item.get("field_match_count") or int((item.get("evidence") or {}).get("evidence_snippet_count") or 0)]
        for pair in pair_results:
            if pair.get("field_match_count", 0) <= 0:
                continue
            source_spec = pair.get("source_spec") or {}
            candidates.append(_build_bundle_candidate([source_spec], target_spec, [pair]))

        best_pairs = sorted(pair_results, key=lambda item: (-int(item.get("field_match_count") or 0), -int((item.get("evidence") or {}).get("evidence_snippet_count") or 0)))[:4]
        for left, right in itertools.combinations(best_pairs, 2):
            left_fields = set(left.get("matched_target_fields") or set())
            right_fields = set(right.get("matched_target_fields") or set())
            combined_fields = left_fields | right_fields
            if not combined_fields or len(combined_fields) <= max(len(left_fields), len(right_fields)):
                continue
            left_spec = left.get("source_spec")
            right_spec = right.get("source_spec")
            if left_spec is None or right_spec is None:
                continue
            candidates.append(_build_bundle_candidate([left_spec, right_spec], target_spec, [left, right]))

    candidates.sort(key=lambda item: (-float(item.get("score") or 0), item.get("bundle_id") or ""))
    selected_targets: set[str] = set()
    deduped: List[Dict[str, Any]] = []
    seen_bundle_ids: set[str] = set()
    for candidate in candidates:
        bundle_id = str(candidate.get("bundle_id") or "").strip()
        if not bundle_id or bundle_id in seen_bundle_ids:
            continue
        seen_bundle_ids.add(bundle_id)
        target_message = str(candidate.get("target_message") or "").strip()
        enriched = dict(candidate)
        enriched["selected"] = target_message not in selected_targets
        if enriched["selected"]:
            selected_targets.add(target_message)
        deduped.append(enriched)
    return deduped


def build_bundle_generation_payload(candidate: Dict[str, Any], source_message_specs: Sequence[Dict[str, Any]], target_message_specs: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    source_by_code = {
        str(spec.get("message_code") or "").strip(): spec
        for spec in source_message_specs
    }
    target_by_code = {
        str(spec.get("message_code") or "").strip(): spec
        for spec in target_message_specs
    }
    bundle_source_specs = [
        source_by_code[code]
        for code in (candidate.get("source_messages") or [])
        if str(code or "").strip() in source_by_code
    ]
    target_spec = target_by_code.get(str(candidate.get("target_message") or "").strip())
    if not bundle_source_specs or target_spec is None:
        raise ValueError(f"无法构造 bundle 载荷: {candidate}")

    source_field_catalog: List[Dict[str, Any]] = []
    source_message: Dict[str, Any] = {}
    alias_to_binding: Dict[str, Dict[str, Any]] = {}
    for source_spec in bundle_source_specs:
        message_code = str(source_spec.get("message_code") or "").strip()
        protocol_name = str(source_spec.get("protocol_name") or "").strip()
        for field in source_spec.get("fields") or []:
            alias = _safe_identifier(message_code, str(field.get("field_name") or field.get("actual_field") or ""))
            suffix = 2
            while alias in alias_to_binding:
                alias = f"{alias}_{suffix}"
                suffix += 1
            binding = {
                "alias_name": alias,
                "protocol": protocol_name,
                "message_code": message_code,
                "actual_field": field.get("actual_field"),
                "display_field": field.get("field_name"),
                "label": field.get("label"),
                "source_path": field.get("path"),
            }
            alias_to_binding[alias] = binding
            source_message[alias] = field.get("default_value")
            source_field_catalog.append(
                {
                    **binding,
                    "field_name": alias,
                    "sample_value": field.get("default_value"),
                    "path_parts": list(field.get("path_parts") or []),
                }
            )

    source_protocol = {
        "name": "_".join(str(spec.get("protocol_name") or "").strip() for spec in bundle_source_specs),
        "protocol_type": "+".join(str(spec.get("protocol_type") or "").strip() for spec in bundle_source_specs),
        "message_code": None if len(bundle_source_specs) > 1 else bundle_source_specs[0].get("message_code"),
        "content": "\n\n".join(str(spec.get("content") or "").strip() for spec in bundle_source_specs if str(spec.get("content") or "").strip()),
        "bundle_id": candidate.get("bundle_id"),
        "source_messages": list(candidate.get("source_messages") or []),
    }
    target_protocol = {
        "name": target_spec.get("protocol_name"),
        "protocol_type": target_spec.get("protocol_type"),
        "message_code": target_spec.get("message_code"),
        "content": target_spec.get("content"),
    }
    source_alias_lookup: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for item in source_field_catalog:
        message_code = str(item.get("message_code") or "").strip().upper()
        for token in (
            item.get("field_name"),
            item.get("display_field"),
            item.get("label"),
            item.get("actual_field"),
        ):
            text = str(token or "").strip().upper()
            if text:
                source_alias_lookup[(message_code, text)] = item

    candidate_target_matches = list(candidate.get("target_field_matches") or [])
    required_target_fields = []
    for field in (target_spec.get("fields") or []):
        target_field_name = str(field.get("field_name") or "").strip()
        target_actual_field = str(field.get("actual_field") or "").strip()
        target_path = str(field.get("path") or "").strip()
        preferred_source_candidates: List[Dict[str, Any]] = []
        seen_preferred: set[str] = set()
        for match in candidate_target_matches:
            if not isinstance(match, dict):
                continue
            if (
                str(match.get("target_field") or "").strip() != target_field_name
                and str(match.get("target_actual_field") or "").strip() != target_actual_field
                and str(match.get("target_path") or "").strip() != target_path
            ):
                continue
            message_code = str(match.get("source_message") or "").strip().upper()
            lookup_keys = [
                (message_code, str(match.get("source_actual_field") or "").strip().upper()),
                (message_code, str(match.get("source_field") or "").strip().upper()),
            ]
            source_binding = None
            for lookup_key in lookup_keys:
                if lookup_key[0] and lookup_key[1] and lookup_key in source_alias_lookup:
                    source_binding = source_alias_lookup[lookup_key]
                    break
            if source_binding is None:
                continue
            alias_name = str(source_binding.get("field_name") or "").strip().upper()
            if not alias_name or alias_name in seen_preferred:
                continue
            seen_preferred.add(alias_name)
            preferred_source_candidates.append(
                {
                    "field_name": alias_name,
                    "actual_field": str(source_binding.get("actual_field") or alias_name).strip() or None,
                    "display_field": str(
                        source_binding.get("display_field")
                        or source_binding.get("label")
                        or source_binding.get("actual_field")
                        or alias_name
                    ).strip() or None,
                    "source_path": str(source_binding.get("source_path") or "").strip() or None,
                    "source_protocol_type": str(source_binding.get("protocol") or "").strip() or None,
                    "source_message_code": str(source_binding.get("message_code") or "").strip() or None,
                    "score": round(float(match.get("score") or 0.0), 4),
                    "hint_source": "sub_message_relation",
                }
            )
        required_target_fields.append(
            {
                "protocol": target_spec.get("protocol_name"),
                "field_name": field.get("field_name"),
                "actual_field": field.get("actual_field"),
                "default_value": field.get("default_value"),
                "bit_length": field.get("bit_length"),
                "label": field.get("label"),
                "path_parts": field.get("path_parts"),
                "description": f"{target_spec.get('message_code')}::{field.get('field_name')}",
                "preferred_source_candidates": preferred_source_candidates,
                "match_hint_summary": "; ".join(
                    f"{item.get('source_message_code') or 'UNKNOWN'}::{item.get('display_field') or item.get('field_name')}"
                    for item in preferred_source_candidates
                ) or None,
            }
        )
    return {
        "bundle_id": candidate.get("bundle_id"),
        "source_specs": bundle_source_specs,
        "target_spec": target_spec,
        "source_protocol": source_protocol,
        "target_protocol": target_protocol,
        "source_message": source_message,
        "source_field_catalog": source_field_catalog,
        "required_target_fields": required_target_fields,
    }


class BundleEvidenceProvider:
    """Combine multiple source-message evidence requests into one provider."""

    def __init__(self, base_provider: Any, bundle_payload: Dict[str, Any]) -> None:
        self.base_provider = base_provider
        self.bundle_payload = bundle_payload
        self.registry = getattr(base_provider, "registry", None)

    def collect_evidence(
        self,
        source_protocol: Dict[str, Any],
        target_protocol: Dict[str, Any],
        source_message: Optional[Any] = None,
        max_snippets_per_role: int = 3,
    ) -> Dict[str, Any]:
        source_specs = self.bundle_payload.get("source_specs") or []
        target_spec = self.bundle_payload.get("target_spec") or {}
        return _collect_trained_doc_evidence(
            self.base_provider,
            source_specs=source_specs,
            target_spec=target_spec if isinstance(target_spec, dict) else target_protocol,
        )
