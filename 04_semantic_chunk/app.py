from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from flask import Flask, jsonify


PROJECT_DIR = Path(__file__).resolve().parent
INTERFACE_ROOT = PROJECT_DIR.parent
LOCAL_API_DIR = PROJECT_DIR / "api_06_semantic_chunk"
LOCAL_APP_PATH = LOCAL_API_DIR / "app.py"

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))
if str(INTERFACE_ROOT) not in sys.path:
    sys.path.insert(0, str(INTERFACE_ROOT))

from runtime_config import apply_runtime_environment, get_service_runner_config
from streaming_utils import is_stream_requested, stream_flask_handler


apply_runtime_environment()


def _purge_local_conflicts() -> None:
    for name in list(sys.modules):
        if name == "shared" or name.startswith("shared.") or name == "api_06_semantic_chunk" or name.startswith("api_06_semantic_chunk."):
            sys.modules.pop(name, None)


def _load_local_semantic_chunk():
    _purge_local_conflicts()
    for path in (str(PROJECT_DIR), str(LOCAL_API_DIR)):
        if path not in sys.path:
            sys.path.insert(0, path)
    spec = importlib.util.spec_from_file_location(
        "interface_project_04_local_api",
        LOCAL_APP_PATH,
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module: {LOCAL_APP_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_local_module = _load_local_semantic_chunk()
impl_semantic_chunk = _local_module.semantic_chunk
impl_update_doc_index = _local_module.update_doc_index


app = Flask(__name__)


@app.route("/api/data/semantic_chunk", methods=["POST"])
def semantic_chunk():
    if is_stream_requested():
        return stream_flask_handler(
            "semantic_chunk",
            impl_semantic_chunk,
            initial_message="语义分块已开始，正在分析块之间的语义关系",
        )
    return impl_semantic_chunk()


@app.route("/api/data/update_doc_index", methods=["POST"])
def update_doc_index():
    if is_stream_requested():
        return stream_flask_handler(
            "update_doc_index",
            impl_update_doc_index,
            initial_message="文档索引更新已开始，正在重建增量索引",
        )
    return impl_update_doc_index()


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "project": "04_semantic_chunk"})


if __name__ == "__main__":
    runner = get_service_runner_config(PROJECT_DIR.name)
    app.run(
        host=runner["host"],
        port=runner["port"],
        debug=runner["debug"],
        threaded=runner["threaded"],
    )
