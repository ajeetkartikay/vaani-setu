"""Workflow state: which stage the case is in, which moves are allowed, and what is left to do.

Only this file moves a case between stages. Every move is checked against TRANSITIONS and against a guard, so neither the
conversation code nor a language model can mark an unfinished case as finished.
"""
from __future__ import annotations

import time

from .rules import LAKH, Facts, dependents, rulebook

COLLECT, DOCS, DONE, ESCALATED = "collect", "docs", "done", "escalated"
TRANSITIONS = {
    COLLECT: {DOCS, DONE, ESCALATED},
    DOCS: {DONE, COLLECT, ESCALATED},
    DONE: {COLLECT, DOCS, ESCALATED},
    ESCALATED: {COLLECT, ESCALATED},
}


class IllegalMove(RuntimeError):
    pass


def move(s, to: str, why: str) -> None:
    if to == s.phase:
        return
    if to not in TRANSITIONS[s.phase]:
        raise IllegalMove(f"{s.phase} -> {to}")
    status = s.decision.status if s.decision else "INCOMPLETE"
    if to in (DOCS, DONE) and status == "INCOMPLETE":
        raise IllegalMove(f"cannot enter '{to}' while facts are missing")
    if to == ESCALATED and status != "ESCALATE":
        raise IllegalMove("cannot escalate without a rule or request that calls for it")
    s.events.append({"event": "stage", "from": s.phase, "to": to, "why": why, "t": time.time()})
    s.phase = to


def expected_questions(f: Facts) -> list[str]:
    """Facts still to ask, including ones that only matter if registration turns out to be required."""
    from .rules import evaluate
    return list(evaluate(f).missing)


STAGES = ["need", "facts", "decision", "documents", "dossier"]


def progress(s, docs: list[dict]) -> dict:
    """The five visible stages with completed / current / pending / blocked, plus the next actions."""
    d = s.decision
    status = d.status if d else "INCOMPLETE"
    missing = expected_questions(s.facts) if status in ("INCOMPLETE", "REQUIRED") else []
    any_fact = any(v is not None for k, v in s.facts.to_dict().items() if k not in ("constitution", "escalate_flags", "bounds"))
    waiting = [r for r in docs if r["status"] != "have" and not r["optional_now"] and not r["conditional"]]
    st = dict.fromkeys(STAGES, "pending")
    st["need"] = "completed" if any_fact or s.pending or status == "ESCALATE" else "current"
    if status == "ESCALATE":
        st.update(facts="completed", decision="blocked", documents="pending", dossier="completed")
    elif status == "INCOMPLETE":
        st["facts"] = "current" if st["need"] == "completed" else "pending"
    else:
        st["facts"] = "current" if missing else "completed"
        st["decision"] = "blocked" if status == "AMBIGUOUS" else "completed"
        if status == "NOT_REQUIRED":
            st["documents"], st["dossier"] = "not_needed", "completed" if s.phase == DONE else "current"
        elif s.phase == DOCS:
            st["documents"] = "current"
        elif s.phase == DONE:
            st["documents"] = "blocked" if waiting else "completed"
            st["dossier"] = "completed"
    actions = []
    if s.pending:
        actions.append({"kind": "confirm", "facts": list(s.pending)})
    if missing:
        actions.append({"kind": "answer", "facts": missing})
    if status in ("REQUIRED",) and s.phase in (DOCS, DONE):
        actions += [{"kind": "arrange", "doc": r["doc"]} for r in waiting]
    if s.conflicts:
        actions.append({"kind": "resolve", "count": len(s.conflicts)})
    if status in ("ESCALATE", "AMBIGUOUS"):
        actions.append({"kind": "ask_expert"})
    done = sum(v in ("completed", "not_needed") for v in st.values())
    return {"stages": [{"id": k, "state": v} for k, v in st.items()], "done": done, "total": len(STAGES),
            "questions_left": len(missing), "actions": actions}


def impact(before_reqs: list[dict], after_reqs: list[dict], changed: dict, before_status: str, after_status: str) -> dict:
    """What a changed fact did: which rules read it, which results moved, and whether the answer moved."""
    old = {r["id"]: r for r in before_reqs}
    touched = sorted({x for k in changed for x in dependents(k)}, key=lambda x: int(x[1:]))
    moved = [{"id": r["id"], "title": r["title"], "from": old[r["id"]]["label"], "to": r["label"], "why": r["explanation"]}
             for r in after_reqs if r["id"] in old and old[r["id"]]["label"] != r["label"]]
    return {"t": time.time(), "facts": [{"fact": k, "from": a, "to": b} for k, (a, b) in changed.items()], "rechecked": touched, "moved": moved,
            "status_from": before_status, "status_to": after_status, "ruleset": rulebook()["version"]}


__all__ = ["LAKH", "move", "progress", "impact", "IllegalMove", "COLLECT", "DOCS", "DONE", "ESCALATED"]
