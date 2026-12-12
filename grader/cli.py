"""Command line interface for the local Moulinette."""
import argparse
from pathlib import Path
import sys
from .modules import load_modules
from .progress import load_state, save_state, module_summary, level_for_xp, record_grade, write_trace
from .norm import check_norm
from .pdf_builder import build_all_pdfs
from .server import serve
from .ui import UI

ROOT = Path(__file__).resolve().parents[1]

def _module(modules, module_id):
    return next((m for m in modules if m.module_id == module_id), None)

def build_parser():
    parser = argparse.ArgumentParser(prog="moulinette", description="forty-fac local 42-style grader")
    sub = parser.add_subparsers(dest="command", required=True)
    status = sub.add_parser("status"); status.add_argument("--no-color", action="store_true")
    graph = sub.add_parser("graph"); graph.add_argument("--no-color", action="store_true")
    grade = sub.add_parser("grade"); grade.add_argument("module_id", nargs="?"); grade.add_argument("ex_id", nargs="?"); grade.add_argument("--verbose", action="store_true"); grade.add_argument("--no-color", action="store_true")
    norm = sub.add_parser("norm"); norm.add_argument("module_id", nargs="?"); norm.add_argument("ex_id", nargs="?"); norm.add_argument("--no-color", action="store_true")
    subject = sub.add_parser("subject"); subject.add_argument("module_id")
    hint = sub.add_parser("hint"); hint.add_argument("module_id"); hint.add_argument("ex_id"); hint.add_argument("--level", type=int, choices=(1,2,3), default=1)
    reset = sub.add_parser("reset"); reset.add_argument("--yes", action="store_true")
    srv = sub.add_parser("serve"); srv.add_argument("--host", default="127.0.0.1"); srv.add_argument("--port", type=int, default=8042)
    pdfs = sub.add_parser("build-pdfs"); pdfs.add_argument("module_id", nargs="?")
    return parser

def main(argv=None):
    args = build_parser().parse_args(argv)
    modules = load_modules(); state = load_state(); ui = UI(getattr(args, "no_color", False))
    if args.command == "serve":
        return serve(host=args.host, port=args.port)
    if args.command == "build-pdfs":
        build_all_pdfs(args.module_id)
        return 0
    if args.command in ("status", "graph"):
        ui.banner()
        if args.command == "status":
            print(f"Level {level_for_xp(state.get('xp', 0)):.2f}  |  {state.get('xp', 0)} XP")
        ui.graph(modules, state); return 0
    if args.command == "reset":
        if not args.yes:
            answer = input("Reset all Moulinette progress? [y/N] ").strip().lower()
            if answer not in ("y", "yes"): print("Cancelled."); return 0
        save_state({"exercises": {}, "xp": 0}); print("Progress reset."); return 0
    if args.command == "subject":
        module = _module(modules, args.module_id)
        if not module: print(f"Unknown module: {args.module_id}", file=sys.stderr); return 1
        path = ROOT / module.directory / "subject.md"
        if path.exists(): print(path.read_text(encoding="utf-8"))
        else: print(f"Subject not written yet: {path}")
        return 0
    if args.command == "hint":
        module = _module(modules, args.module_id)
        exercise = next((e for e in module.exercises if e.ex_id == args.ex_id), None) if module else None
        if not exercise: print("Unknown module or exercise.", file=sys.stderr); return 1
        hints = exercise.hints
        if not hints: print("No hints are available yet."); return 0
        print(hints[min(args.level, len(hints)) - 1]); return 0
    targets = [m for m in modules if not args.module_id or m.module_id == args.module_id]
    if args.module_id and not targets: print(f"Unknown module: {args.module_id}", file=sys.stderr); return 1
    if args.command == "norm":
        errors = 0
        for module in targets:
            for finding in check_norm(ROOT, module, args.ex_id):
                print(finding); errors += finding.severity == "ERROR"
        if not errors: print("Norm OK.")
        return int(errors > 0)
    results = []; target_ok = True
    for module in targets:
        exercises = [e for e in module.exercises if not args.ex_id or e.ex_id == args.ex_id]
        if not exercises:
            print(f"Unknown exercise in {module.module_id}: {args.ex_id}", file=sys.stderr); return 1
        for exercise in exercises:
            result = module.grade_exercise(str(ROOT), exercise.ex_id)
            trace = write_trace(module, result); result.trace = str(trace)
            state = record_grade(module, result)
            ui.result(result, trace)
            if not result.is_bonus and result.score < result.max_score: target_ok = False
            if args.verbose and result.trace: print(result.trace)
        summary = module_summary(module, state)
        target_ok = target_ok and (summary["validated"] if not args.ex_id else True)
    return 0 if target_ok else 1

if __name__ == "__main__":
    raise SystemExit(main())
