import random
from typing import Dict, List, Callable, Any, Optional, Tuple

import numpy as np
import torch


def _state_to_tensor(state, device=None):
    tensor = torch.tensor(state, dtype=torch.float32)
    if device is not None:
        tensor = tensor.to(device)
    return tensor


def _summarize_rewards(rewards: List[float]) -> Dict[str, float]:
    rewards_np = np.array(rewards, dtype=np.float32)
    return {
        "mean_reward": float(np.mean(rewards_np)),
        "std_reward": float(np.std(rewards_np)),
        "min_reward": float(np.min(rewards_np)),
        "max_reward": float(np.max(rewards_np)),
        "median_reward": float(np.median(rewards_np)),
    }


def _normalize_runtime_output(output):
    """
    Normalize runtime lookup outputs so deterministic comparisons remain stable
    even when outputs are dict-like structures.
    """
    if isinstance(output, dict):
        normalized_items = []
        for key, value in sorted(output.items(), key=lambda kv: kv[0]):
            if isinstance(value, float):
                normalized_items.append((key, round(value, 8)))
            elif isinstance(value, list):
                normalized_items.append((key, tuple(value)))
            else:
                normalized_items.append((key, value))
        return tuple(normalized_items)

    if isinstance(output, list):
        return tuple(output)

    return output


def evaluate_policy(
    env,
    policy_fn: Callable,
    episodes: int = 100,
    max_steps: Optional[int] = None,
) -> List[float]:
    """
    Generic policy evaluator.

    policy_fn signature:
        action = policy_fn(state, env)

    Returns:
        list of episode rewards
    """
    rewards = []
    steps_limit = max_steps if max_steps is not None else env.max_steps

    for _ in range(episodes):
        state = env.reset()
        total_reward = 0.0
        done = False
        step = 0

        while not done and step < steps_limit:
            action = int(policy_fn(state, env))
            next_state, reward, done = env.step(action)
            state = next_state
            total_reward += float(reward)
            step += 1

        rewards.append(float(total_reward))

    return rewards


def evaluate_agent(
    agent,
    env,
    episodes: int = 100,
    deterministic: bool = True,
    device: Optional[torch.device] = None,
) -> List[float]:
    """
    Evaluate PPO agent using deterministic or stochastic policy selection.
    """
    if device is None:
        device = next(agent.parameters()).device

    def agent_policy(state, _env):
        state_tensor = _state_to_tensor(state, device=device)
        if deterministic:
            return agent.select_action_deterministic(state_tensor)
        return agent.select_action_stochastic(state_tensor)

    return evaluate_policy(env=env, policy_fn=agent_policy, episodes=episodes)


def evaluate_random_policy(env, episodes: int = 100) -> List[float]:
    """
    Uniform random action baseline.
    """
    def random_policy(_state, _env):
        return random.randint(0, _env.num_actions - 1)

    return evaluate_policy(env=env, policy_fn=random_policy, episodes=episodes)


def evaluate_static_policy(
    env,
    static_action: int = 2,
    episodes: int = 100,
) -> List[float]:
    """
    Static baseline: always choose the same action.
    Default action=2 corresponds to 'medium_task' in the current action space.
    """
    def static_policy(_state, _env):
        return static_action

    return evaluate_policy(env=env, policy_fn=static_policy, episodes=episodes)


def _infer_simple_rule_based_action(state):
    """
    Simple interpretable rule-based baseline over:
        [engagement, motivation, flow, performance]
    """
    eng, mot, flow, perf = [float(x) for x in state]

    if mot < 0.25 and eng < 0.30:
        return 4  # motivation boost

    if flow < 0.20:
        return 5  # flow task

    if perf < 0.30:
        return 1  # easy task

    if perf > 0.75 and flow > 0.65 and mot > 0.45:
        return 3  # hard task

    if eng < 0.35:
        return 4  # motivation boost

    return 2  # medium task


class EnhancedRuleBasedController:
    """
    Stronger handcrafted baseline that uses short-term context.

    This baseline remains interpretable and non-learned, but is more fair
    relative to the richer hidden dynamics of the environment.
    """

    def __init__(self):
        self.last_action = None
        self.same_action_count = 0
        self.recent_states = []

    def reset(self):
        self.last_action = None
        self.same_action_count = 0
        self.recent_states = []

    def act(self, state):
        eng, mot, flow, perf = [float(x) for x in state]

        self.recent_states.append((eng, mot, flow, perf))
        if len(self.recent_states) > 3:
            self.recent_states.pop(0)

        # short-term trend estimates
        if len(self.recent_states) >= 2:
            prev = self.recent_states[-2]
            d_eng = eng - prev[0]
            d_mot = mot - prev[1]
            d_flow = flow - prev[2]
            d_perf = perf - prev[3]
        else:
            d_eng = d_mot = d_flow = d_perf = 0.0

        readiness = 0.40 * perf + 0.30 * flow + 0.30 * mot

        # infer pseudo fatigue / instability from visible deterioration
        visible_strain = 0.0
        if d_eng < -0.015:
            visible_strain += 0.4
        if d_flow < -0.015:
            visible_strain += 0.4
        if d_mot < -0.015:
            visible_strain += 0.3

        # rule priorities

        # 1) Recovery mode
        if mot < 0.28 and eng < 0.32:
            action = 4  # motivation boost
        elif flow < 0.22 and perf < 0.45:
            action = 5  # flow task
        elif visible_strain > 0.6 and readiness < 0.50:
            action = 0  # rest

        # 2) Low-performance support
        elif perf < 0.30:
            if mot < 0.40:
                action = 4
            else:
                action = 1  # easy task

        # 3) Balanced progression zone
        elif 0.45 <= readiness <= 0.70:
            if abs(flow - 0.60) < 0.12 and mot > 0.45:
                action = 2  # medium task
            else:
                action = 5  # flow task

        # 4) High readiness challenge
        elif readiness > 0.70 and flow > 0.55 and mot > 0.45:
            action = 3  # hard task

        # 5) fallback
        elif eng < 0.35 or mot < 0.35:
            action = 4
        else:
            action = 2

        # repetition control
        if self.last_action == action:
            self.same_action_count += 1
        else:
            self.same_action_count = 1
            self.last_action = action

        # avoid repeating same action too much
        if self.same_action_count >= 3:
            if action == 5:
                action = 2
            elif action == 2:
                action = 4 if mot < 0.45 else 3 if readiness > 0.72 else 1
            elif action == 1:
                action = 4
            elif action == 3:
                action = 0 if visible_strain > 0.3 else 5

            # reset repetition after forced switch
            self.same_action_count = 1
            self.last_action = action

        return action


def evaluate_simple_rule_based_policy(env, episodes: int = 100) -> List[float]:
    """
    Original simple handcrafted baseline.
    """
    def simple_rule_based_policy(state, _env):
        return _infer_simple_rule_based_action(state)

    return evaluate_policy(env=env, policy_fn=simple_rule_based_policy, episodes=episodes)


def evaluate_enhanced_rule_based_policy(env, episodes: int = 100) -> List[float]:
    """
    Stronger fair handcrafted baseline using short-term context.
    """
    rewards = []

    for _ in range(episodes):
        controller = EnhancedRuleBasedController()
        controller.reset()

        state = env.reset()
        total_reward = 0.0
        done = False
        step = 0

        while not done and step < env.max_steps:
            action = int(controller.act(state))
            next_state, reward, done = env.step(action)
            state = next_state
            total_reward += float(reward)
            step += 1

        rewards.append(float(total_reward))

    return rewards


def evaluate_rule_based_policy(env, episodes: int = 100) -> List[float]:
    """
    Backward-compatible alias to the stronger rule-based baseline.
    """
    return evaluate_enhanced_rule_based_policy(env=env, episodes=episodes)


def run_baseline_comparison(agent, env, logger=None, config=None) -> Dict[str, Any]:
    """
    Compare PPO against Random, Static, Simple Rule-based, and Enhanced Rule-based baselines.
    """
    config = config or {}
    print("🔬 Running baseline comparison...")

    episodes = int(config.get("eval_episodes", 100))
    deterministic_eval = bool(config.get("deterministic_eval", True))
    device = torch.device(config.get("device", "cpu"))
    static_action = int(config.get("static_baseline_action", 2))

    ppo_rewards = evaluate_agent(
        agent=agent,
        env=env,
        episodes=episodes,
        deterministic=deterministic_eval,
        device=device,
    )
    random_rewards = evaluate_random_policy(env=env, episodes=episodes)
    static_rewards = evaluate_static_policy(
        env=env,
        static_action=static_action,
        episodes=episodes,
    )
    simple_rule_rewards = evaluate_simple_rule_based_policy(env=env, episodes=episodes)
    enhanced_rule_rewards = evaluate_enhanced_rule_based_policy(env=env, episodes=episodes)

    results = {
        "ppo": {
            "rewards": ppo_rewards,
            "summary": _summarize_rewards(ppo_rewards),
        },
        "random": {
            "rewards": random_rewards,
            "summary": _summarize_rewards(random_rewards),
        },
        "static": {
            "rewards": static_rewards,
            "summary": _summarize_rewards(static_rewards),
            "static_action": static_action,
        },
        "simple_rule_based": {
            "rewards": simple_rule_rewards,
            "summary": _summarize_rewards(simple_rule_rewards),
        },
        "enhanced_rule_based": {
            "rewards": enhanced_rule_rewards,
            "summary": _summarize_rewards(enhanced_rule_rewards),
        },
        # backward-compatible field
        "rule_based": {
            "rewards": enhanced_rule_rewards,
            "summary": _summarize_rewards(enhanced_rule_rewards),
        },
    }

    if logger is not None:
        if hasattr(logger, "save_baseline_results"):
            logger.save_baseline_results(results)

        if hasattr(logger, "save_baseline_per_episode"):
            logger.save_baseline_per_episode(
                ppo_rewards=ppo_rewards,
                random_rewards=random_rewards,
                static_rewards=static_rewards,
                rule_based_rewards=enhanced_rule_rewards,
            )

        if hasattr(logger, "plot_baseline_curve"):
            logger.plot_baseline_curve(
                ppo_rewards=ppo_rewards,
                random_rewards=random_rewards,
                static_rewards=static_rewards,
                rule_based_rewards=enhanced_rule_rewards,
            )

    return results


def evaluate_agent_with_action_suppression(
    agent,
    env,
    suppressed_action: int,
    replacement_action: int = 2,
    episodes: int = 100,
    deterministic: bool = True,
    device: Optional[torch.device] = None,
) -> List[float]:
    """
    Action suppression analysis:
    if the selected action equals suppressed_action, replace it with replacement_action.
    """
    if device is None:
        device = next(agent.parameters()).device

    def suppressed_policy(state, _env):
        state_tensor = _state_to_tensor(state, device=device)
        if deterministic:
            action = agent.select_action_deterministic(state_tensor)
        else:
            action = agent.select_action_stochastic(state_tensor)

        if int(action) == int(suppressed_action):
            return int(replacement_action)

        return int(action)

    return evaluate_policy(env=env, policy_fn=suppressed_policy, episodes=episodes)


def run_ablation_study(agent, env, logger=None, config=None) -> Dict[str, Any]:
    """
    Structured action suppression analysis.

    Note:
    This is more honest to describe as action suppression analysis unless you
    retrain separate ablated models. Still, it is much stronger than a single
    one-episode replacement run.
    """
    config = config or {}
    print("🧪 Running action suppression analysis...")

    episodes = int(config.get("eval_episodes", 100))
    deterministic_eval = bool(config.get("deterministic_eval", True))
    replacement_action = int(config.get("ablation_replacement_action", 2))
    device = torch.device(config.get("device", "cpu"))

    full_policy_rewards = evaluate_agent(
        agent=agent,
        env=env,
        episodes=episodes,
        deterministic=deterministic_eval,
        device=device,
    )

    ablation_results = {
        "full_policy": {
            "rewards": full_policy_rewards,
            "summary": _summarize_rewards(full_policy_rewards),
        },
        "suppressed_actions": {},
    }

    for action_removed in range(env.num_actions):
        suppressed_rewards = evaluate_agent_with_action_suppression(
            agent=agent,
            env=env,
            suppressed_action=action_removed,
            replacement_action=replacement_action,
            episodes=episodes,
            deterministic=deterministic_eval,
            device=device,
        )

        ablation_results["suppressed_actions"][f"remove_action_{action_removed}"] = {
            "suppressed_action": int(action_removed),
            "replacement_action": int(replacement_action),
            "rewards": suppressed_rewards,
            "summary": _summarize_rewards(suppressed_rewards),
            "mean_reward_drop_vs_full": float(
                ablation_results["full_policy"]["summary"]["mean_reward"]
                - np.mean(np.array(suppressed_rewards, dtype=np.float32))
            ),
        }

    if logger is not None:
        if hasattr(logger, "save_ablation_results"):
            logger.save_ablation_results(ablation_results)

        if hasattr(logger, "plot_ablation_results"):
            logger.plot_ablation_results(ablation_results)

    return ablation_results


def run_multi_seed_suite(config, train_fn, eval_fn):
    """
    Execute repeated training/evaluation across multiple seeds.

    train_fn signature:
        train_fn(config=config, seed=seed) -> dict

    eval_fn signature:
        eval_fn(config=config, seed=seed) -> dict
    """
    seeds = config.get("seeds", [config.get("seed", 42)])
    all_results = []

    for seed in seeds:
        random.seed(seed)
        np.random.seed(seed)
        torch.manual_seed(seed)

        result = train_fn(config=config, seed=seed)
        eval_result = eval_fn(config=config, seed=seed)

        all_results.append(
            {
                "seed": int(seed),
                "train_result": result,
                "eval_result": eval_result,
                "reward_history": result.get("episode_rewards")
                if isinstance(result, dict)
                else None,
                "final_mean_reward": eval_result.get("mean_reward")
                if isinstance(eval_result, dict)
                else None,
            }
        )

    return all_results


def run_profile_validation(
    env_factory,
    agent,
    profiles,
    episodes: int = 200,
    device: Optional[torch.device] = None,
):
    """
    Evaluate the same trained policy across multiple controlled learner profiles.
    """
    if device is None:
        device = next(agent.parameters()).device

    profile_results = []

    for profile_name in profiles:
        env = env_factory()
        env.apply_profile(profile_name)

        rewards = evaluate_agent(
            agent=agent,
            env=env,
            episodes=episodes,
            deterministic=True,
            device=device,
        )

        profile_results.append(
            {
                "profile": profile_name,
                "episodes": int(episodes),
                "mean_reward": float(np.mean(rewards)),
                "std_reward": float(np.std(rewards)),
                "min_reward": float(np.min(rewards)),
                "max_reward": float(np.max(rewards)),
                "median_reward": float(np.median(rewards)),
            }
        )

    return profile_results


def run_scenario_validation(
    env_factory,
    agent,
    scenarios,
    device: Optional[torch.device] = None,
):
    """
    Evaluate the trained policy across multiple controlled scenarios.

    Expected scenario format:
    {
        "id": "...",
        "name": "...",
        "profile": "stable_high" or None,
        "episodes": 50,
        "max_steps": 50
    }

    Scenario-level variation is primarily controlled through:
    - profile assignment
    - number of episodes
    - max_steps
    - optional env_setup callable
    """
    if device is None:
        device = next(agent.parameters()).device

    scenario_results = []

    for scenario in scenarios:
        rewards = []
        action_traces = []

        for _ in range(scenario.get("episodes", 50)):
            env = env_factory()

            profile_name = scenario.get("profile")
            if profile_name is not None:
                env.apply_profile(profile_name)

            env_setup = scenario.get("env_setup")
            if callable(env_setup):
                env_setup(env)

            state = env.reset()
            total_reward = 0.0
            done = False
            step_idx = 0
            max_steps = scenario.get("max_steps", env.max_steps)

            trace = []

            while not done and step_idx < max_steps:
                action = agent.select_action_deterministic(
                    _state_to_tensor(state, device=device)
                )
                next_state, reward, done = env.step(int(action))

                trace.append(
                    {
                        "step": int(step_idx),
                        "state": state.tolist(),
                        "action": int(action),
                        "reward": float(reward),
                    }
                )

                total_reward += float(reward)
                state = next_state
                step_idx += 1

            rewards.append(float(total_reward))
            action_traces.append(trace)

        scenario_results.append(
            {
                "scenario_id": scenario["id"],
                "scenario_name": scenario["name"],
                "profile": scenario.get("profile"),
                "episodes": int(scenario.get("episodes", 50)),
                "max_steps": int(scenario.get("max_steps", env_factory().max_steps)),
                "mean_reward": float(np.mean(rewards)),
                "std_reward": float(np.std(rewards)),
                "min_reward": float(np.min(rewards)),
                "max_reward": float(np.max(rewards)),
                "median_reward": float(np.median(rewards)),
                "sample_trace": action_traces[0] if action_traces else [],
            }
        )

    return scenario_results


def run_runtime_determinism_tests(policy_lookup_fn, test_states, repeats=100):
    """
    Repeatedly evaluate identical runtime inputs and verify whether outputs remain identical.
    """
    results = []

    for state_key, state_payload in test_states:
        outputs = [policy_lookup_fn(state_payload) for _ in range(repeats)]
        normalized_outputs = [_normalize_runtime_output(o) for o in outputs]
        identical = all(o == normalized_outputs[0] for o in normalized_outputs)

        results.append(
            {
                "state_key": state_key,
                "repeats": int(repeats),
                "identical": bool(identical),
                "reference_output": outputs[0],
            }
        )

    return results


def run_runtime_robustness_tests(policy_lookup_fn, robustness_cases):
    """
    Evaluate runtime lookup behavior under controlled edge or perturbed states.
    """
    results = []

    for case in robustness_cases:
        output = policy_lookup_fn(case["state"])

        results.append(
            {
                "case_id": case["id"],
                "case_type": case["type"],
                "state": case["state"],
                "output": output,
                "success": output is not None,
            }
        )

    return results


def run_extended_validation_suite(
    agent,
    env_factory,
    config,
    train_fn=None,
    eval_fn=None,
    policy_lookup_fn=None,
    test_states=None,
    robustness_cases=None,
):
    """
    Convenience wrapper to execute the broader validation program.

    This function can be called from main.py after training/export.
    """
    device = torch.device(config.get("device", "cpu"))

    results = {}

    if train_fn is not None and eval_fn is not None:
        results["multi_seed"] = run_multi_seed_suite(
            config=config,
            train_fn=train_fn,
            eval_fn=eval_fn,
        )

    profiles = config.get("validation_profiles", [])
    if profiles:
        profile_episodes = int(config.get("profile_eval", {}).get("episodes_per_profile", 200))
        results["profiles"] = run_profile_validation(
            env_factory=env_factory,
            agent=agent,
            profiles=profiles,
            episodes=profile_episodes,
            device=device,
        )

    scenarios = config.get("validation_scenarios", [])
    if scenarios and isinstance(scenarios[0], dict):
        results["scenarios"] = run_scenario_validation(
            env_factory=env_factory,
            agent=agent,
            scenarios=scenarios,
            device=device,
        )

    if policy_lookup_fn is not None and test_states is not None:
        replay_runs = int(config.get("runtime_eval", {}).get("replay_runs", 100))
        results["determinism"] = run_runtime_determinism_tests(
            policy_lookup_fn=policy_lookup_fn,
            test_states=test_states,
            repeats=replay_runs,
        )

    if policy_lookup_fn is not None and robustness_cases is not None:
        results["robustness"] = run_runtime_robustness_tests(
            policy_lookup_fn=policy_lookup_fn,
            robustness_cases=robustness_cases,
        )

    return results