from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from flask import Flask, jsonify


PROJECT_DIR = Path(__file__).resolve().parent
INTERFACE_ROOT = PROJECT_DIR.parent
LOCAL_API_DIR = PROJECT_DIR / "api_03_extract_validate"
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
        if name == "shared" or name.startswith("shared.") or name == "api_03_extract_validate" or name.startswith("api_03_extract_validate."):
            sys.modules.pop(name, None)


def _load_local_extract_validate_qa():
    _purge_local_conflicts()
    for path in (str(PROJECT_DIR), str(LOCAL_API_DIR)):
        if path not in sys.path:
            sys.path.insert(0, path)
    spec = importlib.util.spec_from_file_location(
        "interface_project_06_local_api",
        LOCAL_APP_PATH,
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module: {LOCAL_APP_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.extract_validate_qa


impl_extract_validate_qa = _load_local_extract_validate_qa()


app = Flask(__name__)


@app.route("/api/knowledge/extract_validate_qa", methods=["POST"])
def extract_validate_qa():
    if is_stream_requested():
        return stream_flask_handler(
            "extract_validate_qa",
            impl_extract_validate_qa,
            initial_message="QA抽取校验已开始，正在校验生成结果",
        )
    return impl_extract_validate_qa()


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "project": "06_extract_validate_qa"})


if __name__ == "__main__":
    runner = get_service_runner_config(PROJECT_DIR.name)
    app.run(
        host=runner["host"],
        port=runner["port"],
        debug=runner["debug"],
        threaded=runner["threaded"],
    )
