# -*- coding: utf-8 -*-
"""
本地离线语音识别服务（OpenAI Whisper 兼容接口）
- 监听 127.0.0.1:9000
- POST /v1/audio/transcriptions  (multipart: file, model, language)
- 返回 {"text": "..."}
使用 faster-whisper，默认 CPU int8，模型缓存到本目录 models/ 下。
"""
import io
import json
import os
import sys
import tempfile
import threading
import time
import traceback
from email.parser import BytesParser
from email.policy import default as email_default_policy
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# 国内网络使用 HF 镜像下载模型（必须在导入 huggingface_hub 之前设置）
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_DIR = os.path.join(BASE_DIR, "models")
MODEL_NAME = os.environ.get("WHISPER_MODEL", "small")
HOST = os.environ.get("ASR_HOST", "127.0.0.1")
PORT = int(os.environ.get("ASR_PORT", "9000"))
CPU_THREADS = int(os.environ.get("ASR_THREADS", "8"))

_model = None
_model_lock = threading.Lock()

# 兼容 PyAV 19+：新版 av.open 不再接受 metadata_errors 参数，而 faster-whisper 仍会传入
try:
    import av as _av

    _av_open = _av.open

    def _av_open_compat(*args, **kwargs):
        kwargs.pop("metadata_errors", None)
        return _av_open(*args, **kwargs)

    _av.open = _av_open_compat
except Exception:  # noqa: BLE001
    pass


def get_model():
    global _model
    if _model is None:
        with _model_lock:
            if _model is None:
                from faster_whisper import WhisperModel

                print(f"[ASR] loading model '{MODEL_NAME}' (cpu int8) ...", flush=True)
                t0 = time.time()
                _model = WhisperModel(
                    MODEL_NAME,
                    device="cpu",
                    compute_type="int8",
                    cpu_threads=CPU_THREADS,
                    download_root=MODEL_DIR,
                )
                print(f"[ASR] model loaded in {time.time() - t0:.1f}s", flush=True)
    return _model


def parse_multipart(content_type: str, body: bytes):
    """解析 multipart/form-data，返回 (fields, files)。files: name -> (filename, content_type, data)"""
    header = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode("utf-8")
    msg = BytesParser(policy=email_default_policy).parsebytes(header + body)
    fields = {}
    files = {}
    if not msg.is_multipart():
        return fields, files
    for part in msg.iter_parts():
        name = part.get_param("name", header="content-disposition")
        if not name:
            continue
        filename = part.get_filename()
        payload = part.get_payload(decode=True) or b""
        if filename is not None:
            files[name] = (filename, part.get_content_type(), payload)
        else:
            fields[name] = payload.decode("utf-8", errors="ignore")
    return fields, files


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stdout.write("[ASR] " + (fmt % args) + "\n")
        sys.stdout.flush()

    def _send_json(self, status: int, obj: dict):
        data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path.rstrip("/") in ("/health", "/v1/health", ""):
            self._send_json(200, {"status": "ok", "model": MODEL_NAME})
        else:
            self._send_json(404, {"error": {"message": "not found"}})

    def do_POST(self):
        if not self.path.rstrip("/").endswith("/audio/transcriptions"):
            self._send_json(404, {"error": {"message": "not found"}})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length) if length > 0 else b""
            content_type = self.headers.get("Content-Type", "")
            fields, files = parse_multipart(content_type, body)
            if "file" not in files:
                self._send_json(400, {"error": {"message": "missing file field"}})
                return
            filename, ctype, audio_bytes = files["file"]
            if len(audio_bytes) < 200:
                self._send_json(200, {"text": ""})
                return

            suffix = os.path.splitext(filename or "")[1] or ".webm"
            language = (fields.get("language") or "auto").strip().lower()
            lang = None
            if language and language != "auto":
                lang = "zh" if language.startswith("zh") else language.split("-")[0]

            fd, tmp_path = tempfile.mkstemp(suffix=suffix, prefix="asr_", dir=tempfile.gettempdir())
            try:
                with os.fdopen(fd, "wb") as f:
                    f.write(audio_bytes)
                t0 = time.time()
                model = get_model()
                with _model_lock:
                    segments, info = model.transcribe(
                        tmp_path,
                        language=lang,
                        beam_size=5,
                        vad_filter=True,
                        condition_on_previous_text=False,
                        initial_prompt="以下是普通话的句子，请使用简体中文。",
                    )
                    text = "".join(seg.text for seg in segments).strip()
                print(
                    f"[ASR] {len(audio_bytes)} bytes -> {len(text)} chars in {time.time() - t0:.2f}s (lang={getattr(info, 'language', '?')})",
                    flush=True,
                )
            finally:
                try:
                    os.remove(tmp_path)
                except OSError:
                    pass
            self._send_json(200, {"text": text})
        except Exception as e:  # noqa: BLE001
            traceback.print_exc()
            self._send_json(500, {"error": {"message": f"{type(e).__name__}: {e}"}})


def main():
    print(f"[ASR] listening on http://{HOST}:{PORT} (model={MODEL_NAME})", flush=True)
    # 预加载模型，避免首次请求等待
    try:
        get_model()
    except Exception:  # noqa: BLE001
        traceback.print_exc()
        print("[ASR] model preload failed; will retry on first request", flush=True)
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    server.serve_forever()


if __name__ == "__main__":
    main()
