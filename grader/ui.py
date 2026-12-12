"""ANSI terminal rendering."""
import os
import sys

class UI:
    def __init__(self, no_color=False):
        self.color = not no_color and sys.stdout.isatty()
    def paint(self, text, code):
        return f"\033[{code}m{text}\033[0m" if self.color else text
    def banner(self):
        print(self.paint("╔══════════════════════════════════╗\n║      FORTY-FAC // MOULINETTE     ║\n╚══════════════════════════════════╝", "1;36"))
    def graph(self, modules, state):
        from .progress import module_summary, level_for_xp
        xp = state.get("xp", 0)
        level = level_for_xp(xp)
        print(f"Holy Graph   Level {level:.2f}   XP {xp}  [{('#' * (int(level * 2) % 21)).ljust(20, '.')}]" )
        for m in modules:
            summary = module_summary(m, state)
            status = summary["status"] if summary["validated"] else ("[LOCKED/REC]" if m.prerequisites else "IN PROGRESS")
            if summary["status"] == "OUTSTANDING": status = "OUTSTANDING 125%"
            elif summary["validated"]: status += f" {summary['percent']}%"
            print(f"Ring {m.ring:02d}  {m.module_id:<20} {status:<22} {m.xp:>4} XP  {summary['score']}/{summary['max_score']}")
    def result(self, result, trace_path=None):
        colors = {"OK":"32", "KO":"31", "NOT_IMPLEMENTED":"33", "COMPILE_ERROR":"31", "FORBIDDEN":"31", "TIMEOUT":"31", "MISSING_TOOLCHAIN":"33", "MISSING_FILE":"33", "CRASH":"31", "NORM_ERROR":"31"}
        print(f"{self.paint(result.status, colors.get(result.status, '0'))} {result.ex_id}: {result.title} — {result.score}/{result.max_score}")
        for test in result.tests:
            print(f"  {self.paint(test.status, colors.get(test.status, '0'))} {test.name}: {test.message}")
        if trace_path: print(f"  Trace: {trace_path}")
