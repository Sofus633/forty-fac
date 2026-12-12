from dataclasses import dataclass, field
from typing import Callable, List

VALID_STATUSES = {
    "OK", "KO", "NOT_IMPLEMENTED", "MISSING_FILE", "COMPILE_ERROR",
    "FORBIDDEN", "NORM_ERROR", "TIMEOUT", "CRASH", "MISSING_TOOLCHAIN",
}


@dataclass
class ExerciseSpec:
    ex_id: str
    title: str
    files: List[str]
    points: int
    is_bonus: bool = False
    hints: List[str] = field(default_factory=list)


@dataclass
class TestCaseResult:
    name: str
    passed: bool
    status: str
    message: str = ""
    expected: str = ""
    got: str = ""


@dataclass
class ExerciseGradeResult:
    ex_id: str
    title: str
    status: str
    score: int
    max_score: int
    is_bonus: bool = False
    tests: List[TestCaseResult] = field(default_factory=list)
    trace: str = ""
    duration_ms: int = 0


@dataclass
class ModuleSpec:
    module_id: str
    ring: int
    name: str
    course_ref: str
    language: str
    directory: str
    xp: int
    prerequisites: List[str]
    description: str
    exercises: List[ExerciseSpec]
    grade_exercise: Callable[[str, str], ExerciseGradeResult]
