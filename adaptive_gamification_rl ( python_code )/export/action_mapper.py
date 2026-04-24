from typing import Dict, List


ACTION_NAMES = {
    0: "rest",
    1: "easy_task",
    2: "medium_task",
    3: "hard_task",
    4: "motivation_boost",
    5: "flow_task",
}

VALID_DIFFICULTY_LEVELS = ["veryEasy", "easy", "medium", "hard", "veryHard"]


def _clip01(x: float) -> float:
    return max(0.0, min(1.0, float(x)))


def _infer_current_difficulty(perf: float, flow: float) -> str:
    """
    Approximate current learner difficulty zone from state.

    This is only a deployment-oriented interpretation helper,
    not part of the RL policy itself.
    """
    perf = _clip01(perf)
    flow = _clip01(flow)

    score = 0.7 * perf + 0.3 * flow

    if score < 0.20:
        return "veryEasy"
    elif score < 0.40:
        return "easy"
    elif score < 0.60:
        return "medium"
    elif score < 0.80:
        return "hard"
    else:
        return "veryHard"


def _difficulty_rank(level: str) -> int:
    if level not in VALID_DIFFICULTY_LEVELS:
        raise ValueError(
            f"Unknown difficulty level '{level}'. "
            f"Expected one of {VALID_DIFFICULTY_LEVELS}."
        )
    return VALID_DIFFICULTY_LEVELS.index(level)


def _difficulty_from_rank(rank: int) -> str:
    rank = max(0, min(rank, len(VALID_DIFFICULTY_LEVELS) - 1))
    return VALID_DIFFICULTY_LEVELS[rank]


def _shift_difficulty(level: str, delta: int) -> str:
    return _difficulty_from_rank(_difficulty_rank(level) + int(delta))


def _difficulty_change_label(current_level: str, next_level: str) -> str:
    current_rank = _difficulty_rank(current_level)
    next_rank = _difficulty_rank(next_level)

    if next_rank > current_rank:
        return "increase"
    elif next_rank < current_rank:
        return "decrease"
    return "maintain"


def _state_flags(eng: float, mot: float, flow: float, perf: float) -> Dict[str, bool]:
    return {
        "low_engagement": eng < 0.35,
        "low_motivation": mot < 0.35,
        "low_flow": flow < 0.30,
        "high_flow": flow > 0.70,
        "low_performance": perf < 0.35,
        "high_performance": perf > 0.70,
    }


def _action_group(action: int) -> str:
    if action == 0:
        return "recovery"
    if action in (1, 2, 3):
        return "difficulty_regulation"
    if action == 4:
        return "motivational_support"
    if action == 5:
        return "flow_regulation"
    return "unknown"


def _build_decision(
    action: int,
    source_action: str,
    current_difficulty: str,
    next_difficulty: str,
    reason: str,
    pedagogical_effect: str,
    support_strategy: str,
    decision_type: str,
    flags: Dict[str, bool],
    state: List[float],
) -> Dict:
    eng, mot, flow, perf = [float(x) for x in state]

    return {
        "source_action_id": int(action),
        "source_action_name": source_action,
        "action_group": _action_group(action),
        "decision_type": decision_type,
        "difficulty_change": _difficulty_change_label(current_difficulty, next_difficulty),
        "difficulty_rank_before": _difficulty_rank(current_difficulty),
        "difficulty_rank_after": _difficulty_rank(next_difficulty),
        "difficulty_delta": _difficulty_rank(next_difficulty) - _difficulty_rank(current_difficulty),
        "current_difficulty": current_difficulty,
        "next_difficulty": next_difficulty,
        "support_strategy": support_strategy,
        "reason": reason,
        "pedagogical_effect": pedagogical_effect,
        "state_interpretation": {
            "eng": eng,
            "mot": mot,
            "flow": flow,
            "perf": perf,
        },
        "state_flags": flags,
    }


def map_action_to_decision(action: int, state: List[float]) -> Dict:
    """
    Map a training-time action into a deployment-oriented decision.

    Important:
    - The RL training action space contains 6 actions.
    - The deployment layer emphasizes difficulty regulation as the primary
      executable mechanism, while preserving the original action semantics
      through explicit metadata fields.
    - This avoids collapsing distinct training actions into misleading
      identical deployment labels without explanation.
    """
    if len(state) != 4:
        raise ValueError("State must contain exactly 4 values: [eng, mot, flow, perf].")

    eng, mot, flow, perf = [_clip01(x) for x in state]
    flags = _state_flags(eng, mot, flow, perf)

    if action not in ACTION_NAMES:
        raise ValueError(f"Unknown action '{action}'. Supported actions: {list(ACTION_NAMES.keys())}")

    source_action = ACTION_NAMES[action]
    current_difficulty = _infer_current_difficulty(perf=perf, flow=flow)

    # Action 0: Rest
    if action == 0:
        next_difficulty = _shift_difficulty(current_difficulty, -1)

        reason = "Recovery-oriented intervention selected to reduce overload and stabilize learner state."
        if flags["low_motivation"] or flags["low_engagement"]:
            reason = "Low motivation or engagement suggests a lighter next step with recovery support."
        elif flags["low_flow"]:
            reason = "Low flow indicates mismatch or overload; reducing pressure supports re-entry."

        return _build_decision(
            action=action,
            source_action=source_action,
            current_difficulty=current_difficulty,
            next_difficulty=next_difficulty,
            reason=reason,
            pedagogical_effect="Reduce pressure, recover engagement, and prevent overload.",
            support_strategy="recovery_support",
            decision_type="recovery",
            flags=flags,
            state=state,
        )

    # Action 1: Easy task
    elif action == 1:
        if current_difficulty in ["hard", "veryHard"]:
            next_difficulty = _shift_difficulty(current_difficulty, -1)
        else:
            next_difficulty = "easy" if current_difficulty != "veryEasy" else "veryEasy"

        reason = "A simpler task was selected to reinforce confidence and support short-term success."
        if flags["low_performance"]:
            reason = "Low performance suggests moving toward an easier task to rebuild success momentum."
        elif flags["low_motivation"]:
            reason = "A lower challenge level may help restore motivation through achievable progress."

        return _build_decision(
            action=action,
            source_action=source_action,
            current_difficulty=current_difficulty,
            next_difficulty=next_difficulty,
            reason=reason,
            pedagogical_effect="Stabilize learning and improve confidence through manageable challenge.",
            support_strategy="confidence_reinforcement",
            decision_type="supportive_simplification",
            flags=flags,
            state=state,
        )

    # Action 2: Medium task
    elif action == 2:
        next_difficulty = "medium"

        reason = "A moderate challenge was selected to maintain balanced progress."
        if flags["high_performance"] and not flags["low_flow"]:
            reason = "Performance is sufficient for maintaining a moderate challenge without over-escalation."
        elif flags["low_flow"]:
            reason = "A medium-level task can help restore challenge-skill balance."

        return _build_decision(
            action=action,
            source_action=source_action,
            current_difficulty=current_difficulty,
            next_difficulty=next_difficulty,
            reason=reason,
            pedagogical_effect="Maintain balanced challenge and preserve learning stability.",
            support_strategy="balanced_progression",
            decision_type="balanced_regulation",
            flags=flags,
            state=state,
        )

    # Action 3: Hard task
    elif action == 3:
        next_difficulty = _shift_difficulty(current_difficulty, +1)

        reason = "A harder task was selected to increase challenge and promote advancement."
        if flags["high_performance"] and flags["high_flow"]:
            reason = "High performance and strong flow support progression to a harder challenge."
        elif flags["high_performance"]:
            reason = "High performance supports upward difficulty adjustment."

        return _build_decision(
            action=action,
            source_action=source_action,
            current_difficulty=current_difficulty,
            next_difficulty=next_difficulty,
            reason=reason,
            pedagogical_effect="Increase challenge to promote progression and avoid under-stimulation.",
            support_strategy="challenge_escalation",
            decision_type="progressive_escalation",
            flags=flags,
            state=state,
        )

    # Action 4: Motivation boost
    elif action == 4:
        if flags["low_motivation"] or flags["low_engagement"]:
            next_difficulty = _shift_difficulty(current_difficulty, -1)
        else:
            next_difficulty = current_difficulty

        reason = "A motivation-oriented intervention was selected to restore learner willingness and persistence."
        if flags["low_motivation"]:
            reason = "Low motivation directly triggered a supportive intervention before further escalation."
        elif flags["low_engagement"]:
            reason = "Motivational support was selected to prevent disengagement."

        return _build_decision(
            action=action,
            source_action=source_action,
            current_difficulty=current_difficulty,
            next_difficulty=next_difficulty,
            reason=reason,
            pedagogical_effect="Support persistence and motivational recovery before increasing challenge.",
            support_strategy="motivation_support",
            decision_type="motivational_support",
            flags=flags,
            state=state,
        )

    # Action 5: Flow task
    elif action == 5:
        if perf >= 0.70 and flow >= 0.50:
            next_difficulty = "hard"
        elif perf >= 0.40:
            next_difficulty = "medium"
        else:
            next_difficulty = "easy"

        reason = "A flow-oriented task was selected to improve challenge-skill alignment."
        if flags["low_flow"]:
            reason = "Low flow indicates imbalance; the next task is chosen to restore challenge-skill fit."
        elif flags["high_flow"] and flags["high_performance"]:
            reason = "Strong flow and performance support maintaining an optimized challenge band."

        return _build_decision(
            action=action,
            source_action=source_action,
            current_difficulty=current_difficulty,
            next_difficulty=next_difficulty,
            reason=reason,
            pedagogical_effect="Improve challenge-skill balance and sustain productive engagement.",
            support_strategy="flow_alignment",
            decision_type="flow_regulation",
            flags=flags,
            state=state,
        )

    raise RuntimeError("Unhandled action mapping case.")