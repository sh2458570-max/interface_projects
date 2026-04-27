from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

from flask import Flask, jsonify


PROJECT_DIR = Path(__file__).resolve().parent
INTERFACE_ROOT = PROJECT_DIR.parent
LOCAL_API_DIR = PROJECT_DIR / "api_01_upload_split"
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
        if name == "shared" or name.startswith("shared.") or name == "api_01_upload_split" or name.startswith("api_01_upload_split."):
            sys.modules.pop(name, None)


def _load_local_upload_split():
    _purge_local_conflicts()
    for path in (str(PROJECT_DIR), str(LOCAL_API_DIR)):
        if path not in sys.path:
            sys.path.insert(0, path)
    spec = importlib.util.spec_from_file_location(
        "interface_project_02_local_api",
        LOCAL_APP_PATH,
    )
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot load module: {LOCAL_APP_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_local_module = _load_local_upload_split()
impl_upload_split = _local_module.upload_split
impl_upload_split_status = _local_module.upload_split_status
impl_upload_split_stream = _local_module.upload_split_stream


app = Flask(__name__)


@app.route("/api/data/upload_split", methods=["POST"])
def upload_split():
    if is_stream_requested():
        return stream_flask_handler(
            "upload_split",
            impl_upload_split,
            initial_message="文件上传成功后正在进行切分与入库",
        )
    return impl_upload_split()


@app.route("/api/data/upload_split/status", methods=["GET"])
def upload_split_status():
    return impl_upload_split_status()


@app.route("/api/data/upload_split/stream", methods=["GET"])
def upload_split_stream():
    return impl_upload_split_stream()


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "healthy", "project": "02_upload_split"})


if __name__ == "__main__":
    runner = get_service_runner_config(PROJECT_DIR.name)
    app.run(
        host=runner["host"],
        port=runner["port"],
        debug=runner["debug"],
        threaded=runner["threaded"],
    )
