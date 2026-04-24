import random
from typing import Dict, Any, Optional

import numpy as np
import torch
import torch.nn.functional as F
from torch.nn.utils import clip_grad_norm_


def train_agent(
    agent,
    env,
    config,
    logger=None,
    seed: Optional[int] = None,
    profile_name: Optional[str] = None,
    scenario_name: Optional[str] = None,
):
    """
    PPO-style training loop with:
    - rollout collection
    - GAE computation
    - minibatch PPO updates
    - optional structured logging

    Expected config keys (with sensible defaults if missing):
        episodes
        gamma
        gae_lambda
        clip_epsilon
        update_epochs
        batch_size
        entropy_coef
        value_loss_coef
        max_grad_norm
        normalize_advantages
        device
    """

    num_episodes = int(config.get("episodes", 1000))
    gamma = float(config.get("gamma", 0.99))
    gae_lambda = float(config.get("gae_lambda", 0.95))
    clip_epsilon = float(config.get("clip_epsilon", 0.2))
    update_epochs = int(config.get("update_epochs", 10))
    batch_size = int(config.get("batch_size", 64))
    entropy_coef = float(config.get("entropy_coef", 0.01))
    value_loss_coef = float(config.get("value_loss_coef", 0.5))
    max_grad_norm = float(config.get("max_grad_norm", 0.5))
    normalize_advantages = bool(config.get("normalize_advantages", True))
    device = torch.device(config.get("device", "cpu"))

    print_every = int(config.get("print_every", max(1, num_episodes // 100)))

    if seed is None:
        seed = config.get("seed", None)

    if seed is not None:
        _set_seed(seed)

    agent.to(device)
    optimizer = agent.optimizer

    training_history = []

    for episode in range(num_episodes):
        rollout = _collect_rollout(
            agent=agent,
            env=env,
            device=device,
            logger=logger,
            episode=episode,
        )

        advantages, returns = _compute_gae_and_returns(
            rewards=rollout["rewards"],
            values=rollout["values"],
            dones=rollout["dones"],
            gamma=gamma,
            gae_lambda=gae_lambda,
            device=device,
        )

        states = rollout["states"]
        actions = rollout["actions"]
        old_log_probs = rollout["log_probs"]

        if normalize_advantages and advantages.numel() > 1:
            advantages = (advantages - advantages.mean()) / (advantages.std(unbiased=False) + 1e-8)

        update_stats = _ppo_update(
            agent=agent,
            optimizer=optimizer,
            states=states,
            actions=actions,
            old_log_probs=old_log_probs,
            advantages=advantages,
            returns=returns,
            clip_epsilon=clip_epsilon,
            update_epochs=update_epochs,
            batch_size=batch_size,
            entropy_coef=entropy_coef,
            value_loss_coef=value_loss_coef,
            max_grad_norm=max_grad_norm,
        )

        episode_reward = float(rollout["rewards"].sum().item())
        episode_length = int(rollout["states"].shape[0])

        recent_rewards = [e["episode_reward"] for e in training_history[-20:]]
        moving_avg_reward = float(np.mean(recent_rewards)) if recent_rewards else episode_reward

        episode_summary = {
            "episode": episode,
            "episode_reward": episode_reward,
            "episode_length": episode_length,
            "policy_loss": float(update_stats["policy_loss"]),
            "value_loss": float(update_stats["value_loss"]),
            "entropy": float(update_stats["entropy"]),
            "total_loss": float(update_stats["total_loss"]),
            "mean_advantage": float(advantages.mean().item()),
            "mean_return": float(returns.mean().item()),
            "final_state": rollout["final_state"],
            "moving_avg_reward": moving_avg_reward,
            "seed": seed,
            "profile_name": profile_name,
            "scenario_name": scenario_name,
        }

        training_history.append(episode_summary)

        if logger is not None and hasattr(logger, "log_episode"):
            logger.log_episode(**episode_summary)

        if episode % print_every == 0 or episode == num_episodes - 1:
            print(
                f"Episode {episode:>5} | "
                f"Reward: {episode_reward:>8.4f} | "
                f"Length: {episode_length:>3} | "
                f"Policy Loss: {episode_summary['policy_loss']:.4f} | "
                f"Value Loss: {episode_summary['value_loss']:.4f} | "
                f"Entropy: {episode_summary['entropy']:.4f}"
            )

    episode_rewards = [entry["episode_reward"] for entry in training_history]

    return {
        "agent": agent,
        "env": env,
        "training_history": training_history,
        "episode_rewards": episode_rewards,
        "seed": seed,
        "profile_name": profile_name,
        "scenario_name": scenario_name,
    }


def _collect_rollout(
    agent,
    env,
    device,
    logger=None,
    episode: int = 0,
    max_steps: Optional[int] = None,
) -> Dict[str, Any]:
    """
    Collect one full episode rollout using stochastic policy sampling.
    """

    agent.eval()

    states = []
    actions = []
    rewards = []
    dones = []
    log_probs = []
    values = []

    state = env.reset()
    done = False
    step = 0
    steps_limit = max_steps if max_steps is not None else env.max_steps

    while not done and step < steps_limit:
        state_tensor = torch.tensor(state, dtype=torch.float32, device=device)

        details = agent.select_action_stochastic(state_tensor, return_details=True)
        action = int(details["action"])
        log_prob = float(details["log_prob"])
        value = float(details["value"])

        next_state, reward, done = env.step(action)

        states.append(state_tensor)
        actions.append(action)
        rewards.append(float(reward))
        dones.append(float(done))
        log_probs.append(log_prob)
        values.append(value)

        if logger is not None and hasattr(logger, "log_step"):
            log_payload = {
                "episode": episode,
                "step": step,
                "state": state.tolist() if hasattr(state, "tolist") else list(state),
                "action": action,
                "reward": float(reward),
            }

            if hasattr(env, "last_reward_components") and env.last_reward_components is not None:
                log_payload["reward_components"] = env.last_reward_components

            logger.log_step(**log_payload)

        state = next_state
        step += 1

    states_tensor = torch.stack(states).to(device)
    actions_tensor = torch.tensor(actions, dtype=torch.long, device=device)
    rewards_tensor = torch.tensor(rewards, dtype=torch.float32, device=device)
    dones_tensor = torch.tensor(dones, dtype=torch.float32, device=device)
    log_probs_tensor = torch.tensor(log_probs, dtype=torch.float32, device=device)
    values_tensor = torch.tensor(values, dtype=torch.float32, device=device)

    return {
        "states": states_tensor,
        "actions": actions_tensor,
        "rewards": rewards_tensor,
        "dones": dones_tensor,
        "log_probs": log_probs_tensor,
        "values": values_tensor,
        "final_state": state.tolist() if hasattr(state, "tolist") else list(state),
    }


def _compute_gae_and_returns(rewards, values, dones, gamma, gae_lambda, device):
    """
    Proper GAE computation with done masking.

    For each timestep t:
        delta_t = r_t + gamma * V(s_{t+1}) * (1 - done_t) - V(s_t)
        A_t = delta_t + gamma * lambda * (1 - done_t) * A_{t+1}
        R_t = A_t + V(s_t)
    """

    T = rewards.shape[0]

    advantages = torch.zeros(T, dtype=torch.float32, device=device)
    returns = torch.zeros(T, dtype=torch.float32, device=device)

    next_advantage = 0.0
    next_value = 0.0

    for t in reversed(range(T)):
        mask = 1.0 - dones[t]
        delta = rewards[t] + gamma * next_value * mask - values[t]
        next_advantage = delta + gamma * gae_lambda * mask * next_advantage
        advantages[t] = next_advantage
        returns[t] = advantages[t] + values[t]
        next_value = values[t]

    return advantages, returns


def _ppo_update(
    agent,
    optimizer,
    states,
    actions,
    old_log_probs,
    advantages,
    returns,
    clip_epsilon,
    update_epochs,
    batch_size,
    entropy_coef,
    value_loss_coef,
    max_grad_norm,
) -> Dict[str, float]:
    """
    PPO minibatch update loop.
    """

    agent.train()

    num_samples = states.shape[0]
    batch_size = min(batch_size, num_samples)

    last_policy_loss = 0.0
    last_value_loss = 0.0
    last_entropy = 0.0
    last_total_loss = 0.0

    for _ in range(update_epochs):
        indices = torch.randperm(num_samples, device=states.device)

        for start in range(0, num_samples, batch_size):
            end = start + batch_size
            batch_idx = indices[start:end]

            batch_states = states[batch_idx]
            batch_actions = actions[batch_idx]
            batch_old_log_probs = old_log_probs[batch_idx]
            batch_advantages = advantages[batch_idx]
            batch_returns = returns[batch_idx]

            new_log_probs, values_pred, entropy, _ = agent.evaluate_actions(batch_states, batch_actions)

            ratio = torch.exp(new_log_probs - batch_old_log_probs)

            surr1 = ratio * batch_advantages
            surr2 = torch.clamp(ratio, 1.0 - clip_epsilon, 1.0 + clip_epsilon) * batch_advantages

            policy_loss = -torch.min(surr1, surr2).mean()
            value_loss = F.mse_loss(values_pred, batch_returns)
            entropy_mean = entropy.mean()

            total_loss = policy_loss + value_loss_coef * value_loss - entropy_coef * entropy_mean

            optimizer.zero_grad()
            total_loss.backward()
            clip_grad_norm_(agent.parameters(), max_grad_norm)
            optimizer.step()

            last_policy_loss = float(policy_loss.item())
            last_value_loss = float(value_loss.item())
            last_entropy = float(entropy_mean.item())
            last_total_loss = float(total_loss.item())

    return {
        "policy_loss": last_policy_loss,
        "value_loss": last_value_loss,
        "entropy": last_entropy,
        "total_loss": last_total_loss,
    }


def _set_seed(seed: int):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)