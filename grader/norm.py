"""Small, dependency-free style checker inspired by Norminette."""
from dataclasses import dataclass
from pathlib import Path
import re


@dataclass
class NormFinding:
    path: str
    line: int
    severity: str
    message: str

    def __str__(self):
        where = f":{self.line}" if self.line else ""
        return f"{self.severity}: {self.path}{where}: {self.message}"


def check_norm(project_root, module_spec, ex_id=None):
    root = Path(project_root).resolve()
    exercises = [e for e in module_spec.exercises if ex_id is None or e.ex_id == ex_id]
    findings = []
    seen = set()
    language = module_spec.language.lower()
    for exercise in exercises:
        for rel in exercise.files:
            path = (root / module_spec.directory / rel).resolve()
            if path in seen:
                continue
            seen.add(path)
            try:
                path.relative_to(root)
            except ValueError:
                findings.append(NormFinding(rel, 0, "ERROR", "file path escapes project"))
                continue
            if not path.is_file():
                findings.append(NormFinding(str(path.relative_to(root)), 0, "ERROR", "missing file"))
                continue
            try:
                lines = path.read_text(encoding="utf-8").splitlines()
            except (OSError, UnicodeError) as exc:
                findings.append(NormFinding(str(path.relative_to(root)), 0, "ERROR", f"cannot read file: {exc}"))
                continue
            relpath = str(path.relative_to(root))
            for number, line in enumerate(lines, 1):
                if line.rstrip(" \t") != line:
                    findings.append(NormFinding(relpath, number, "ERROR", "trailing whitespace"))
                if len(line) > 120:
                    findings.append(NormFinding(relpath, number, "ERROR", f"line is {len(line)} chars (max 120)"))
                elif len(line) > 100:
                    findings.append(NormFinding(relpath, number, "WARN", f"line is {len(line)} chars (soft limit 100)"))
                if "\t" in line and " " in line[:len(line) - len(line.lstrip())]:
                    findings.append(NormFinding(relpath, number, "ERROR", "mixed tabs and spaces in indentation"))
                if language.startswith("python"):
                    if re.search(r"^\s*from\s+\S+\s+import\s+\*", line):
                        findings.append(NormFinding(relpath, number, "ERROR", "wildcard import is forbidden"))
                    if re.search(r"\b(eval|exec)\s*\(", line):
                        findings.append(NormFinding(relpath, number, "ERROR", "eval/exec is forbidden"))
                elif "ocaml" in language or language == "ml":
                    if re.search(r"\b(ref|while|for)\b|:=", line):
                        findings.append(NormFinding(relpath, number, "ERROR", "imperative construct in pure OCaml"))
            if "java" in language and path.suffix == ".java":
                content = "\n".join(lines)
                declared_types = re.findall(r"\b(?:class|interface|record|enum)\s+(\w+)", content)
                if not declared_types:
                    findings.append(NormFinding(relpath, 0, "ERROR", "Java source must declare a top-level type"))
                elif path.stem not in declared_types:
                    findings.append(NormFinding(relpath, 0, "WARN", "filename does not match a declared type"))
    return findings
