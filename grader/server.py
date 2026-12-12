"""Local HTTP server for the interactive 42 Holy Graph, Subject Reader, and Moulinette Grader."""
from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
from pathlib import Path
import threading
from urllib.parse import parse_qs, urlparse

from .modules import load_modules
from .norm import check_norm
from .pdf_builder import build_module_pdf
from .progress import (
    level_for_xp,
    load_state,
    module_summary,
    record_grade,
    save_state,
    write_trace,
)

ROOT = Path(__file__).resolve().parents[1]
_STATE_LOCK = threading.Lock()


def _serialize_state(modules, state):
    summaries = {m.module_id: module_summary(m, state) for m in modules}
    xp = int(state.get("xp", 0) or 0)
    return {
        "exercises": state.get("exercises", {}),
        "xp": xp,
        "level": round(level_for_xp(xp), 4),
        "summaries": summaries,
    }


def _serialize_modules(modules):
    out = []
    for m in modules:
        out.append({
            "id": m.module_id,
            "ring": m.ring,
            "name": m.name,
            "course_ref": m.course_ref,
            "language": m.language,
            "directory": m.directory,
            "xp": m.xp,
            "prerequisites": m.prerequisites,
            "description": m.description,
            "exercises": [
                {
                    "id": e.ex_id,
                    "title": e.title,
                    "files": e.files,
                    "points": e.points,
                    "is_bonus": e.is_bonus,
                    "hint_count": len(e.hints),
                }
                for e in m.exercises
            ],
        })
    return out


class MoulinetteHandler(BaseHTTPRequestHandler):
    server_version = "Moulinette42/1.0"

    def log_message(self, fmt, *args):
        # Compact single-line request log
        print(f"[moulinette-web] {self.address_string()} {fmt % args}", flush=True)

    def _send_json(self, status_code: int, payload: dict):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> dict:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            return {}
        if length <= 0 or length > 1_048_576:
            return {}
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
            return data if isinstance(data, dict) else {}
        except (UnicodeDecodeError, json.JSONDecodeError):
            return {}

    def _find_module(self, modules, module_id: str):
        return next((m for m in modules if m.module_id == module_id), None)

    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path
        query = parse_qs(parsed.query)

        if path == "/favicon.ico":
            self.send_response(204)
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            return

        if path == "/api/health":
            return self._send_json(200, {"ok": True, "mode": "local-server", "name": "forty-fac", "root": str(ROOT)})

        if path == "/api/modules":
            modules = load_modules()
            return self._send_json(200, {"modules": _serialize_modules(modules)})

        if path == "/api/state":
            modules = load_modules()
            with _STATE_LOCK:
                state = load_state()
            return self._send_json(200, _serialize_state(modules, state))

        if path.startswith("/subjects/") and path.endswith(".pdf"):
            module_id = path[len("/subjects/"):-len(".pdf")].strip("/")
            modules = load_modules()
            module = self._find_module(modules, module_id)
            if not module:
                return self._send_json(404, {"error": f"Unknown module: {module_id}"})
            try:
                pdf_path = build_module_pdf(module, force=False)
            except Exception as exc:
                return self._send_json(500, {"error": f"PDF generation failed: {exc}"})
            data = pdf_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.send_header("Content-Disposition", f'inline; filename="forty-fac_{module.module_id}.pdf"')
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
            return

        if path.startswith("/project/"):
            target = (ROOT / "project.html").resolve()
            if not target.is_file():
                return self._send_json(404, {"error": "project.html not found"})
            data = target.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
            return

        if path.startswith("/api/subject/"):
            module_id = path[len("/api/subject/"):].strip("/")
            modules = load_modules()
            module = self._find_module(modules, module_id)
            if not module:
                return self._send_json(404, {"error": f"Unknown module: {module_id}"})
            subject_path = (ROOT / module.directory / "subject.md").resolve()
            if not subject_path.is_file():
                return self._send_json(404, {"error": f"Subject file not found for {module_id}"})
            markdown = subject_path.read_text(encoding="utf-8")
            return self._send_json(200, {
                "module_id": module.module_id,
                "name": module.name,
                "ring": module.ring,
                "language": module.language,
                "path": str(subject_path),
                "rel_path": f"{module.directory}/subject.md",
                "markdown": markdown,
            })

        if path.startswith("/api/hint/"):
            parts = [p for p in path[len("/api/hint/"):].split("/") if p]
            if len(parts) != 2:
                return self._send_json(400, {"error": "Expected /api/hint/<module_id>/<ex_id>"})
            module_id, ex_id = parts
            modules = load_modules()
            module = self._find_module(modules, module_id)
            if not module:
                return self._send_json(404, {"error": f"Unknown module: {module_id}"})
            ex = next((e for e in module.exercises if e.ex_id == ex_id), None)
            if not ex:
                return self._send_json(404, {"error": f"Unknown exercise: {ex_id}"})
            try:
                level = int(query.get("level", ["1"])[0])
            except ValueError:
                level = 1
            level = max(1, min(level, max(1, len(ex.hints))))
            hint = ex.hints[level - 1] if ex.hints else "Aucun indice disponible pour cet exercice."
            return self._send_json(200, {
                "module_id": module_id,
                "ex_id": ex_id,
                "level": level,
                "max_level": len(ex.hints),
                "hint": hint,
            })

        # Static files within ROOT
        rel = "holygraph.html" if path in ("/", "") else path.lstrip("/")
        if rel.startswith(".") and not rel.startswith(".moulinette/"):
            return self._send_json(403, {"error": "Forbidden"})
        target = (ROOT / rel).resolve()
        try:
            target.relative_to(ROOT)
        except ValueError:
            return self._send_json(403, {"error": "Forbidden"})
        if not target.is_file():
            return self._send_json(404, {"error": f"Not found: /{rel}"})

        ctype, _ = mimetypes.guess_type(str(target))
        if target.suffix == ".md":
            ctype = "text/markdown; charset=utf-8"
        elif target.suffix == ".json":
            ctype = "application/json; charset=utf-8"
        elif target.suffix == ".pdf":
            ctype = "application/pdf"
        elif target.suffix == ".html":
            ctype = "text/html; charset=utf-8"
        elif not ctype:
            ctype = "application/octet-stream"

        data = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        parsed = urlparse(self.path)
        path = parsed.path
        body = self._read_json_body()
        modules = load_modules()

        if path == "/api/grade":
            module_id = body.get("module_id")
            ex_id = body.get("ex_id") or None
            targets = [m for m in modules if not module_id or m.module_id == module_id]
            if module_id and not targets:
                return self._send_json(404, {"error": f"Unknown module: {module_id}"})

            graded = []
            for module in targets:
                exercises = [e for e in module.exercises if not ex_id or e.ex_id == ex_id]
                if ex_id and not exercises:
                    return self._send_json(404, {"error": f"Unknown exercise {ex_id} in {module.module_id}"})
                for ex in exercises:
                    res = module.grade_exercise(str(ROOT), ex.ex_id)
                    raw_trace = res.trace
                    with _STATE_LOCK:
                        trace_path = write_trace(module, res)
                        state = record_grade(module, res)
                    graded.append({
                        "module_id": module.module_id,
                        "ex_id": res.ex_id,
                        "title": res.title,
                        "status": res.status,
                        "score": res.score,
                        "max_score": res.max_score,
                        "is_bonus": res.is_bonus,
                        "duration_ms": res.duration_ms,
                        "trace": raw_trace,
                        "trace_path": str(trace_path),
                        "tests": [
                            {
                                "name": t.name,
                                "passed": t.passed,
                                "status": t.status,
                                "message": t.message,
                                "expected": t.expected,
                                "got": t.got,
                            }
                            for t in res.tests
                        ],
                    })

            with _STATE_LOCK:
                final_state = load_state()
            return self._send_json(200, {
                "ok": True,
                "results": graded,
                "state": _serialize_state(modules, final_state),
            })

        if path == "/api/norm":
            module_id = body.get("module_id") or None
            ex_id = body.get("ex_id") or None
            targets = [m for m in modules if not module_id or m.module_id == module_id]
            if module_id and not targets:
                return self._send_json(404, {"error": f"Unknown module: {module_id}"})
            findings = []
            for module in targets:
                for f in check_norm(ROOT, module, ex_id):
                    findings.append({
                        "module_id": module.module_id,
                        "path": f.path,
                        "line": f.line,
                        "severity": f.severity,
                        "message": f.message,
                        "text": str(f),
                    })
            error_count = sum(1 for f in findings if f["severity"] == "ERROR")
            warn_count = sum(1 for f in findings if f["severity"] == "WARN")
            return self._send_json(200, {
                "ok": error_count == 0,
                "error_count": error_count,
                "warn_count": warn_count,
                "findings": findings,
            })

        if path == "/api/reset":
            with _STATE_LOCK:
                save_state({"exercises": {}, "xp": 0})
                fresh = load_state()
            return self._send_json(200, {
                "ok": True,
                "state": _serialize_state(modules, fresh),
            })

        return self._send_json(404, {"error": f"Unknown endpoint: {path}"})


def serve(host: str = "127.0.0.1", port: int = 8042) -> int:
    httpd = ThreadingHTTPServer((host, port), MoulinetteHandler)
    url = f"http://{host}:{port}/"
    print(f"forty-fac // Moulinette Web Server listening on {url}", flush=True)
    print("Press Ctrl+C to stop.", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Moulinette Web Server.", flush=True)
    finally:
        httpd.server_close()
    return 0
