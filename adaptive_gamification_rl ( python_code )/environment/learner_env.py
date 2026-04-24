import numpy as np


class LearnerEnv:
    """
    Advanced deployment-aligned learner environment.

    Observable state:
        [engagement, motivation, flow, performance]

    Hidden internal dynamics:
        - fatigue
        - boredom
        - fatigue_debt
        - recovery_momentum
        - phase_bias
        - last_action / repetition count

    Action semantics:
        0 -> Rest
        1 -> Easy task
        2 -> Medium task
        3 -> Hard task
        4 -> Motivation boost
        5 -> Flow task
    """

    def __init__(self, config):
        self.num_states = int(config.get("num_states", 4))
        self.num_actions = int(config.get("num_actions", 6))
        self.max_steps = int(config.get("max_steps_per_episode", 50))
        self.active_profile = "default"

        self.initial_state = np.array(
            config.get("initial_state", [0.55, 0.55, 0.50, 0.45]),
            dtype=np.float32,
        )

        if self.initial_state.shape[0] != 4:
            raise ValueError(
                "initial_state must contain exactly 4 values: "
                "[engagement, motivation, flow, performance]"
            )

        reward_cfg = config.get("reward", {})
        self.reward_weights = {
            "engagement": float(reward_cfg.get("engagement_weight", 0.22)),
            "motivation": float(reward_cfg.get("motivation_weight", 0.20)),
            "flow": float(reward_cfg.get("flow_weight", 0.23)),
            "performance": float(reward_cfg.get("performance_weight", 0.35)),
        }

        self.penalties = {
            "overload": float(reward_cfg.get("overload_penalty", 0.08)),
            "instability": float(reward_cfg.get("instability_penalty", 0.03)),
            "repetition": float(reward_cfg.get("repetition_penalty", 0.025)),
            "collapse": float(reward_cfg.get("collapse_penalty", 0.15)),
            "terminal_bonus": float(reward_cfg.get("terminal_bonus", 0.0)),
            "debt": float(reward_cfg.get("fatigue_debt_penalty", 0.035)),
        }

        self.reward_clip = reward_cfg.get("reward_clip", None)
        self.reward_normalization = bool(reward_cfg.get("reward_normalization", False))

        dyn_cfg = config.get("dynamics", {})
        self.transition_noise = float(dyn_cfg.get("transition_noise", 0.01))
        self.phase_switch_noise = float(dyn_cfg.get("phase_switch_noise", 0.08))

        # Preserve base defaults for safe profile switching
        self.base_initial_state = self.initial_state.copy()
        self.base_transition_noise = self.transition_noise
        self.base_phase_switch_noise = self.phase_switch_noise

        self.current_step = 0
        self.state = None
        self.last_reward_components = None

        # hidden states
        self.fatigue = 0.20
        self.boredom = 0.10
        self.fatigue_debt = 0.0
        self.recovery_momentum = 0.0
        self.phase_bias = 0.0  # negative => learner needs recovery, positive => ready for challenge
        self.last_action = None
        self.same_action_count = 0

    def reset(self):
        self.current_step = 0

        noise = np.random.normal(0.0, 0.04, size=4).astype(np.float32)
        state = self.initial_state + noise
        state = np.clip(state, 0.15, 0.85).astype(np.float32)
        self.state = state

        # Default hidden-state initialization
        self.fatigue = float(np.clip(np.random.normal(0.22, 0.05), 0.05, 0.40))
        self.boredom = float(np.clip(np.random.normal(0.10, 0.04), 0.0, 0.25))
        self.fatigue_debt = float(np.clip(np.random.normal(0.03, 0.02), 0.0, 0.10))
        self.recovery_momentum = 0.0

        # Profile-specific hidden-state initialization
        if self.active_profile == "stable_high":
            self.fatigue = float(np.clip(np.random.normal(0.14, 0.03), 0.05, 0.22))
            self.boredom = float(np.clip(np.random.normal(0.05, 0.02), 0.00, 0.12))
            self.fatigue_debt = float(np.clip(np.random.normal(0.01, 0.01), 0.00, 0.04))

        elif self.active_profile == "slow_consistent":
            self.fatigue = float(np.clip(np.random.normal(0.20, 0.03), 0.10, 0.28))
            self.boredom = float(np.clip(np.random.normal(0.08, 0.03), 0.02, 0.16))
            self.fatigue_debt = float(np.clip(np.random.normal(0.03, 0.015), 0.00, 0.07))

        elif self.active_profile == "fluctuating":
            self.fatigue = float(np.clip(np.random.normal(0.24, 0.04), 0.12, 0.35))
            self.boredom = float(np.clip(np.random.normal(0.14, 0.04), 0.04, 0.24))
            self.fatigue_debt = float(np.clip(np.random.normal(0.05, 0.02), 0.00, 0.10))

        elif self.active_profile == "low_motivation":
            self.fatigue = float(np.clip(np.random.normal(0.30, 0.04), 0.15, 0.45))
            self.boredom = float(np.clip(np.random.normal(0.18, 0.04), 0.05, 0.30))
            self.fatigue_debt = float(np.clip(np.random.normal(0.08, 0.03), 0.02, 0.15))

        elif self.active_profile == "recovery":
            self.fatigue = float(np.clip(np.random.normal(0.26, 0.03), 0.15, 0.35))
            self.boredom = float(np.clip(np.random.normal(0.16, 0.03), 0.06, 0.25))
            self.fatigue_debt = float(np.clip(np.random.normal(0.07, 0.02), 0.02, 0.12))
            self.recovery_momentum = 0.04

        # phase bias initializes from learner readiness
        _, motivation, flow, performance = [float(x) for x in state]
        readiness = 0.45 * performance + 0.30 * flow + 0.25 * motivation
        self.phase_bias = float(np.clip((readiness - 0.5) * 0.8, -0.35, 0.35))

        self.last_action = None
        self.same_action_count = 0
        self.last_reward_components = None

        return self.state.copy()

    def step(self, action):
        if self.state is None:
            raise RuntimeError("Environment must be reset before calling step().")

        action = int(action)
        if not (0 <= action < self.num_actions):
            raise ValueError(f"Invalid action {action}. Expected range [0, {self.num_actions - 1}].")

        engagement, motivation, flow, performance = [float(x) for x in self.state]
        prev_state = self.state.copy()

        # repetition tracking
        if self.last_action == action:
            self.same_action_count += 1
        else:
            self.same_action_count = 1
            self.last_action = action

        repetition_pressure = max(0, self.same_action_count - 1)

        # learner phase
        # negative phase_bias -> recovery-friendly regime
        # positive phase_bias -> progression-friendly regime
        phase_adjustment = np.random.normal(0.0, self.phase_switch_noise)
        self.phase_bias = float(np.clip(self.phase_bias + 0.15 * phase_adjustment, -0.5, 0.5))

        # challenge target now depends on phase context as well
        base_challenge_target = {
            0: 0.15,
            1: 0.30,
            2: 0.55,
            3: 0.82,
            4: 0.22,
            5: 0.62,
        }[action]

        challenge_target = float(np.clip(base_challenge_target + 0.10 * self.phase_bias, 0.05, 0.95))

        # skill is observable-like but imperfectly aligned with hidden constraints
        skill = 0.55 * performance + 0.25 * motivation + 0.20 * flow
        mismatch = abs(skill - challenge_target)

        d_eng = 0.0
        d_mot = 0.0
        d_flow = 0.0
        d_perf = 0.0

        # ---------------------------
        # base action dynamics
        # ---------------------------
        if action == 0:  # Rest
            d_eng -= 0.025
            d_mot += 0.020
            d_flow += 0.015
            d_perf -= 0.012
            self.fatigue -= 0.09
            self.fatigue_debt -= 0.04
            self.recovery_momentum += 0.06
            self.boredom += 0.012
            self.phase_bias -= 0.04

        elif action == 1:  # Easy task
            d_eng += 0.010
            d_mot += 0.018
            d_flow += 0.004
            d_perf += 0.014
            self.fatigue += 0.012
            self.fatigue_debt += 0.004
            self.recovery_momentum -= 0.01
            self.boredom += 0.024
            self.phase_bias -= 0.01

        elif action == 2:  # Medium task
            d_eng += 0.018
            d_mot += 0.010
            d_flow += 0.020
            d_perf += 0.024
            self.fatigue += 0.024
            self.fatigue_debt += 0.010
            self.recovery_momentum -= 0.02
            self.boredom += 0.012
            self.phase_bias += 0.015

        elif action == 3:  # Hard task
            d_eng += 0.014
            d_mot -= 0.016
            d_flow -= 0.010
            d_perf += 0.038
            self.fatigue += 0.060
            self.fatigue_debt += 0.028
            self.recovery_momentum -= 0.05
            self.boredom -= 0.010
            self.phase_bias += 0.035

        elif action == 4:  # Motivation boost
            d_eng += 0.014
            d_mot += 0.050
            d_flow += 0.004
            d_perf -= 0.004
            self.fatigue -= 0.008
            self.fatigue_debt -= 0.010
            self.recovery_momentum += 0.03
            self.boredom -= 0.020
            self.phase_bias -= 0.03

        elif action == 5:  # Flow task
            d_eng += 0.020
            d_mot += 0.014
            d_flow += 0.032
            d_perf += 0.018
            self.fatigue += 0.028
            self.fatigue_debt += 0.012
            self.recovery_momentum -= 0.015
            self.boredom += 0.006
            self.phase_bias += 0.02

        # ---------------------------
        # state-dependent utility
        # ---------------------------
        # good alignment improves flow/performance, poor alignment harms them
        d_flow += 0.030 * (1.0 - mismatch) - 0.085 * mismatch
        d_perf += 0.022 * (1.0 - mismatch)
        d_mot -= 0.040 * mismatch

        # recovery actions are especially useful when debt is high
        if action in (0, 4):
            recovery_gain = 0.03 * min(self.fatigue_debt + max(self.fatigue - 0.35, 0.0), 0.5) / 0.5
            d_mot += recovery_gain
            d_flow += 0.5 * recovery_gain

        # hard/flow actions are better only when learner is actually ready
        readiness = 0.40 * performance + 0.30 * flow + 0.30 * motivation
        if action in (3, 5):
            if readiness > 0.62 and self.fatigue < 0.45:
                d_perf += 0.015
                d_eng += 0.010
            else:
                d_perf -= 0.018
                d_flow -= 0.020
                d_mot -= 0.015

        # medium task becomes strong only in balanced zone
        if action == 2:
            balance_bonus = 1.0 - abs(flow - 0.60) - 0.5 * abs(motivation - 0.58)
            d_perf += max(balance_bonus, -0.2) * 0.012

        # easy task becomes less useful if overused or if learner is already ready
        if action == 1:
            if readiness > 0.60:
                d_eng -= 0.015
                d_flow -= 0.012
            if repetition_pressure > 1:
                d_mot -= 0.015

        # ---------------------------
        # delayed hidden effects
        # ---------------------------
        self.fatigue = float(np.clip(self.fatigue, 0.0, 1.0))
        self.boredom = float(np.clip(self.boredom, 0.0, 1.0))
        self.fatigue_debt = float(np.clip(self.fatigue_debt, 0.0, 1.0))
        self.recovery_momentum = float(np.clip(self.recovery_momentum, -0.25, 0.25))
        self.phase_bias = float(np.clip(self.phase_bias, -0.5, 0.5))

        # debt creates delayed downside
        if self.fatigue_debt > 0.18:
            excess = (self.fatigue_debt - 0.18) / 0.82
            d_eng -= 0.040 * excess
            d_flow -= 0.035 * excess
            d_perf -= 0.030 * excess

        # fatigue harms effectiveness nonlinearly
        if self.fatigue > 0.50:
            excess = (self.fatigue - 0.50) / 0.50
            d_eng -= 0.055 * excess
            d_perf -= 0.045 * excess
            d_flow -= 0.040 * excess

        # boredom accumulates more sharply under repetitive low-challenge behavior
        if self.boredom > 0.32:
            excess = (self.boredom - 0.32) / 0.68
            d_eng -= 0.065 * excess
            d_flow -= 0.050 * excess
            d_mot -= 0.025 * excess

        # repetition hurts more when combined with easy/flow repetition
        if repetition_pressure > 0:
            rep_scale = min(repetition_pressure, 6) / 6.0
            d_eng -= 0.040 * rep_scale
            d_flow -= 0.035 * rep_scale
            d_mot -= 0.025 * rep_scale
            if action in (1, 5):
                d_eng -= 0.015 * rep_scale
                self.boredom += 0.015 * rep_scale

        # recovery momentum helps after good recovery sequences
        if self.recovery_momentum > 0.05:
            boost = min(self.recovery_momentum, 0.20)
            d_eng += 0.015 * boost / 0.20
            d_flow += 0.010 * boost / 0.20

        # very low motivation or flow impairs learning quality
        if motivation < 0.28:
            d_perf -= 0.018
            d_eng -= 0.010

        if flow < 0.25:
            d_perf -= 0.016
            d_eng -= 0.014

        # natural drift
        d_eng -= 0.010
        d_mot -= 0.008
        d_flow -= 0.010
        d_perf -= 0.003

        # micro stochasticity
        noise_scale = self.transition_noise
        d_eng += np.random.normal(0.0, noise_scale)
        d_mot += np.random.normal(0.0, noise_scale)
        d_flow += np.random.normal(0.0, noise_scale)
        d_perf += np.random.normal(0.0, noise_scale * 0.8)

        # diminishing returns near saturation
        d_perf *= (1.0 - 0.70 * performance)
        d_eng *= (1.0 - 0.48 * engagement)
        d_mot *= (1.0 - 0.46 * motivation)
        d_flow *= (1.0 - 0.48 * flow)

        # update observable state
        engagement = np.clip(engagement + d_eng, 0.0, 1.0)
        motivation = np.clip(motivation + d_mot, 0.0, 1.0)
        flow = np.clip(flow + d_flow, 0.0, 1.0)
        performance = np.clip(performance + d_perf, 0.0, 1.0)

        # slow hidden decay/recovery
        self.fatigue = float(np.clip(self.fatigue - 0.010, 0.0, 1.0))
        self.boredom = float(np.clip(self.boredom - 0.004, 0.0, 1.0))
        self.fatigue_debt = float(np.clip(self.fatigue_debt - 0.006, 0.0, 1.0))
        self.recovery_momentum = float(np.clip(self.recovery_momentum * 0.92, -0.25, 0.25))

        new_state = np.array(
            [engagement, motivation, flow, performance],
            dtype=np.float32,
        )

        reward = self._compute_reward(
            prev_state=prev_state,
            new_state=new_state,
            action=action,
            mismatch=mismatch,
            repetition_pressure=repetition_pressure,
        )

        self.state = new_state
        self.current_step += 1

        collapse = (
            new_state[0] < 0.10
            or new_state[1] < 0.10
            or (new_state[0] < 0.18 and new_state[2] < 0.18)
        )

        done = self.current_step >= self.max_steps or collapse

        if collapse:
            reward -= self.penalties["collapse"]

        if done and self.penalties["terminal_bonus"] != 0.0 and not collapse:
            reward += self.penalties["terminal_bonus"]

        if self.reward_clip is not None:
            low, high = self.reward_clip
            reward = float(np.clip(reward, low, high))

        return self.state.copy(), float(reward), done

    def _compute_reward(self, prev_state, new_state, action, mismatch, repetition_pressure):
        prev_eng, prev_mot, prev_flow, prev_perf = [float(x) for x in prev_state]
        new_eng, new_mot, new_flow, new_perf = [float(x) for x in new_state]

        d_eng = new_eng - prev_eng
        d_mot = new_mot - prev_mot
        d_flow = new_flow - prev_flow
        d_perf = new_perf - prev_perf

        reward = (
            self.reward_weights["engagement"] * d_eng
            + self.reward_weights["motivation"] * d_mot
            + self.reward_weights["flow"] * d_flow
            + self.reward_weights["performance"] * d_perf
        )

        flow_target_bonus = 0.016 * (1.0 - abs(new_flow - 0.65))
        motivation_target_bonus = 0.010 * (1.0 - abs(new_mot - 0.60))
        reward += flow_target_bonus + motivation_target_bonus

        mismatch_penalty = 0.055 * mismatch
        reward -= mismatch_penalty

        overload_penalty = 0.0
        if action == 3 and (self.fatigue > 0.58 or self.fatigue_debt > 0.16 or mismatch > 0.32):
            overload_penalty = self.penalties["overload"]
            reward -= overload_penalty

        instability_penalty = 0.0
        spread = float(np.max(new_state) - np.min(new_state))
        if spread > 0.60:
            instability_penalty = self.penalties["instability"]
            reward -= instability_penalty

        repetition_penalty = 0.0
        if repetition_pressure > 0:
            repetition_penalty = self.penalties["repetition"] * min(repetition_pressure, 6) / 6.0
            reward -= repetition_penalty

        debt_penalty = 0.0
        if self.fatigue_debt > 0.15:
            debt_penalty = self.penalties["debt"] * min(self.fatigue_debt, 0.6) / 0.6
            reward -= debt_penalty

        if self.reward_normalization:
            total_weight = sum(self.reward_weights.values())
            if total_weight > 0:
                reward /= total_weight

        self.last_reward_components = {
            "delta_engagement": float(d_eng),
            "delta_motivation": float(d_mot),
            "delta_flow": float(d_flow),
            "delta_performance": float(d_perf),
            "flow_target_bonus": float(flow_target_bonus),
            "motivation_target_bonus": float(motivation_target_bonus),
            "mismatch_penalty": float(mismatch_penalty),
            "overload_penalty": float(overload_penalty),
            "instability_penalty": float(instability_penalty),
            "repetition_penalty": float(repetition_penalty),
            "debt_penalty": float(debt_penalty),
            "fatigue": float(self.fatigue),
            "boredom": float(self.boredom),
            "fatigue_debt": float(self.fatigue_debt),
            "recovery_momentum": float(self.recovery_momentum),
            "phase_bias": float(self.phase_bias),
            "total_reward": float(reward),
        }

        return float(reward)

    def get_state_dict(self):
        if self.state is None:
            return None

        return {
            "engagement": float(self.state[0]),
            "motivation": float(self.state[1]),
            "flow": float(self.state[2]),
            "performance": float(self.state[3]),
        }

    def get_runtime_metadata(self):
        return {
            "active_profile": self.active_profile,
            "fatigue": float(self.fatigue),
            "boredom": float(self.boredom),
            "fatigue_debt": float(self.fatigue_debt),
            "recovery_momentum": float(self.recovery_momentum),
            "phase_bias": float(self.phase_bias),
            "same_action_count": int(self.same_action_count),
        }

    def clear_profile(self):
        self.active_profile = "default"
        self.initial_state = self.base_initial_state.copy()
        self.transition_noise = self.base_transition_noise
        self.phase_switch_noise = self.base_phase_switch_noise

    def apply_profile(self, profile_name: str):
        """
        Apply a controlled learner-profile preset by adjusting
        initial observable state and selected hidden-dynamics parameters.
        """
        self.initial_state = self.base_initial_state.copy()
        self.transition_noise = self.base_transition_noise
        self.phase_switch_noise = self.base_phase_switch_noise

        if profile_name in (None, "default"):
            self.active_profile = "default"
            return

        self.active_profile = profile_name

        if profile_name == "stable_high":
            self.initial_state = np.array([0.70, 0.72, 0.68, 0.65], dtype=np.float32)
            self.transition_noise = 0.005
            self.phase_switch_noise = 0.03

        elif profile_name == "slow_consistent":
            self.initial_state = np.array([0.55, 0.58, 0.52, 0.45], dtype=np.float32)
            self.transition_noise = 0.008
            self.phase_switch_noise = 0.04

        elif profile_name == "fluctuating":
            self.initial_state = np.array([0.55, 0.50, 0.48, 0.45], dtype=np.float32)
            self.transition_noise = 0.025
            self.phase_switch_noise = 0.12

        elif profile_name == "low_motivation":
            self.initial_state = np.array([0.42, 0.35, 0.45, 0.40], dtype=np.float32)
            self.transition_noise = 0.015
            self.phase_switch_noise = 0.08

        elif profile_name == "recovery":
            self.initial_state = np.array([0.40, 0.42, 0.38, 0.35], dtype=np.float32)
            self.transition_noise = 0.010
            self.phase_switch_noise = 0.05

        else:
            raise ValueError(f"Unknown profile: {profile_name}")