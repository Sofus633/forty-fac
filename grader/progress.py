"""Progress persistence, validation scoring, XP and traces."""
import json
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / ".moulinette"
STATE = DATA / "state.json"


def load_state():
    try:
        return json.loads(STATE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"exercises": {}, "xp": 0}


def save_state(state):
    DATA.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def module_summary(module, state):
    entries = state.get("exercises", {}).get(module.module_id, {})
    required = [e for e in module.exercises if not e.is_bonus]
    bonus = [e for e in module.exercises if e.is_bonus]
    maximum = sum(max(0, e.points) for e in required)
    raw = sum(min(e.points, max(0, entries.get(e.ex_id, {}).get("score", 0))) for e in required)
    mandatory_pct = int(raw * 100 / maximum) if maximum else 0
    validated = mandatory_pct >= 80
    earned = raw if raw < maximum else maximum
    bonus_earned = sum(min(e.points, max(0, entries.get(e.ex_id, {}).get("score", 0))) for e in bonus) if raw == maximum else 0
    return {"score": raw, "max_score": maximum, "percent": mandatory_pct, "validated": validated,
            "bonus": bonus_earned, "total": earned + bonus_earned,
            "status": "OUTSTANDING" if bonus_earned and bonus_earned >= sum(e.points for e in bonus) else "VALIDATED" if validated else "IN PROGRESS"}


def level_for_xp(xp):
    # 42's early levels require progressively more XP; extrapolate the curve beyond level 21.
    remaining = max(0, xp)
    level = 0
    while level < 100:
        need = 1000 + level * 500
        if remaining < need:
            return level + remaining / need
        remaining -= need
        level += 1
    return float(level)


def record_grade(module, result):
    state = load_state()
    bucket = state.setdefault("exercises", {}).setdefault(module.module_id, {})
    previous = bucket.get(result.ex_id, {}).get("score", 0)
    bucket[result.ex_id] = {"score": max(previous, result.score), "max_score": result.max_score,
                            "status": result.status, "updated": datetime.now(timezone.utc).isoformat()}
    # XP reflects best progress, weighted by module XP and earned grade fraction.
    xp = 0
    for spec in _registered_modules():
        summary = module_summary(spec, state)
        xp += int(spec.xp * (summary["score"] / summary["max_score"])) if summary["max_score"] else 0
        if summary["validated"]:
            xp += int(spec.xp * summary["bonus"] / max(1, sum(e.points for e in spec.exercises if e.is_bonus))) if any(e.is_bonus for e in spec.exercises) else 0
    state["xp"] = xp
    save_state(state)
    return state


def _registered_modules():
    from .modules import load_modules
    return load_modules()


def write_trace(module, result):
    trace_dir = DATA / "traces"
    trace_dir.mkdir(parents=True, exist_ok=True)
    lines = [f"{module.module_id} / {result.ex_id}: {result.status} ({result.score}/{result.max_score})", result.trace]
    lines.extend(f"[{t.status}] {t.name}: {t.message}" for t in result.tests)
    content = "\n".join(lines).rstrip() + "\n"
    path = trace_dir / f"{module.module_id}_{result.ex_id}.log"
    path.write_text(content, encoding="utf-8")
    latest = trace_dir / f"{module.module_id}_latest.log"
    latest.write_text(content, encoding="utf-8")
    return path
