import torch
import torch.nn as nn
import torch.optim as optim
from torch.distributions import Categorical


class PPOAgent(nn.Module):
    """
    PPO-style actor-critic agent.

    Main design goals:
    - Clear separation between stochastic training-time action selection
      and deterministic evaluation/export-time action selection.
    - Cleaner API for PPO training loops.
    - Easier inspection of action probabilities, log-probabilities, entropy,
      and state values.
    """

    ACTION_LABELS = {
        0: "Rest",
        1: "Easy task",
        2: "Medium task",
        3: "Hard task",
        4: "Motivation boost",
        5: "Flow task",
    }

    def __init__(
        self,
        num_states,
        num_actions,
        lr=1e-3,
        hidden_sizes=(128, 64),
        activation="relu"
    ):
        super().__init__()

        self.num_states = int(num_states)
        self.num_actions = int(num_actions)
        self.hidden_sizes = tuple(hidden_sizes)
        self.activation_name = str(activation).lower()
        self.learning_rate = float(lr)

        act_layer = self._get_activation(self.activation_name)

        # Actor network
        self.actor = nn.Sequential(
            nn.Linear(self.num_states, self.hidden_sizes[0]),
            act_layer(),
            nn.Linear(self.hidden_sizes[0], self.hidden_sizes[1]),
            act_layer(),
            nn.Linear(self.hidden_sizes[1], self.num_actions)
        )

        # Critic network
        self.critic = nn.Sequential(
            nn.Linear(self.num_states, self.hidden_sizes[0]),
            act_layer(),
            nn.Linear(self.hidden_sizes[0], self.hidden_sizes[1]),
            act_layer(),
            nn.Linear(self.hidden_sizes[1], 1)
        )

        self.optimizer = optim.Adam(self.parameters(), lr=self.learning_rate)

    def _get_activation(self, name):
        name = str(name).lower()
        if name == "relu":
            return nn.ReLU
        if name == "tanh":
            return nn.Tanh
        if name == "gelu":
            return nn.GELU
        raise ValueError(f"Unsupported activation '{name}'. Use: relu, tanh, gelu.")

    def forward(self, state):
        """
        Forward pass.

        Args:
            state: shape [state_dim] or [batch_size, state_dim]

        Returns:
            logits: shape [num_actions] or [batch_size, num_actions]
            value:  shape [1] or [batch_size]
        """
        if state.dim() not in (1, 2):
            raise ValueError("state must have shape [state_dim] or [batch_size, state_dim]")

        if state.dim() == 1:
            state = state.unsqueeze(0)

        logits = self.actor(state)
        value = self.critic(state).squeeze(-1)

        return logits, value

    def get_action_distribution(self, state):
        """
        Returns a categorical distribution over actions.
        """
        logits, value = self.forward(state)
        probs = torch.softmax(logits, dim=-1)
        dist = Categorical(probs=probs)
        return dist, value, probs

    def select_action(self, state, deterministic=False, return_details=False):
        """
        Select an action from the current policy.

        Args:
            state: torch tensor of shape [state_dim] or [batch_size, state_dim]
            deterministic: if True, use argmax; otherwise sample stochastically
            return_details: if True, also return log_prob, value, entropy, probs

        Returns:
            If return_details=False:
                int action
            If return_details=True:
                dict with:
                    - action
                    - log_prob
                    - value
                    - entropy
                    - probs
                    - action_label
        """
        with torch.no_grad():
            dist, value, probs = self.get_action_distribution(state)

            if deterministic:
                action = torch.argmax(probs, dim=-1)
                log_prob = torch.log(
                    probs.gather(-1, action.unsqueeze(-1)).squeeze(-1).clamp(min=1e-8)
                )
            else:
                action = dist.sample()
                log_prob = dist.log_prob(action)

            entropy = dist.entropy()

            if action.numel() == 1:
                action_item = int(action.item())
                log_prob_item = float(log_prob.item())
                value_item = float(value.squeeze().item())
                entropy_item = float(entropy.mean().item())
                probs_item = probs.squeeze(0).cpu().numpy().tolist()
                action_label = self.get_action_label(action_item)
            else:
                action_item = action.cpu().numpy().tolist()
                log_prob_item = log_prob.cpu().numpy().tolist()
                value_item = value.cpu().numpy().tolist()
                entropy_item = entropy.cpu().numpy().tolist()
                probs_item = probs.cpu().numpy().tolist()
                action_label = [self.get_action_label(a) for a in action_item]

        if not return_details:
            return action_item

        return {
            "action": action_item,
            "action_label": action_label,
            "log_prob": log_prob_item,
            "value": value_item,
            "entropy": entropy_item,
            "probs": probs_item,
        }

    def select_action_stochastic(self, state, return_details=False):
        """
        Training-time policy sampling.
        """
        return self.select_action(
            state,
            deterministic=False,
            return_details=return_details
        )

    def select_action_deterministic(self, state, return_details=False):
        """
        Evaluation/export-time action selection using argmax.
        """
        return self.select_action(
            state,
            deterministic=True,
            return_details=return_details
        )

    def get_export_decision(self, state):
        """
        Export-friendly deterministic decision info.
        Returns action, probabilities, and critic value in a structured form.
        """
        return self.select_action_deterministic(state, return_details=True)

    def evaluate_actions(self, states, actions):
        """
        Evaluate a batch of states/actions for PPO loss computation.

        Args:
            states:  tensor [batch_size, state_dim]
            actions: tensor [batch_size]

        Returns:
            log_probs: tensor [batch_size]
            values: tensor [batch_size]
            entropy: tensor [batch_size]
            probs: tensor [batch_size, num_actions]
        """
        dist, values, probs = self.get_action_distribution(states)
        log_probs = dist.log_prob(actions)
        entropy = dist.entropy()
        return log_probs, values, entropy, probs

    def get_state_value(self, state):
        """
        Get critic value only.
        """
        with torch.no_grad():
            _, value = self.forward(state)
            if value.numel() == 1:
                return float(value.item())
            return value.cpu().numpy().tolist()

    def get_policy_probs(self, state):
        """
        Get policy probabilities only.
        """
        with torch.no_grad():
            logits, _ = self.forward(state)
            probs = torch.softmax(logits, dim=-1)
            if probs.shape[0] == 1:
                return probs.squeeze(0).cpu().numpy().tolist()
            return probs.cpu().numpy().tolist()

    def get_action_label(self, action: int) -> str:
        return self.ACTION_LABELS.get(int(action), f"Action {action}")

    def save(self, path):
        torch.save(
            {
                "model_state_dict": self.state_dict(),
                "optimizer_state_dict": self.optimizer.state_dict(),
                "num_states": self.num_states,
                "num_actions": self.num_actions,
                "hidden_sizes": self.hidden_sizes,
                "activation": self.activation_name,
                "learning_rate": self.learning_rate,
            },
            path
        )

    def load(self, path, map_location=None, load_optimizer=True):
        checkpoint = torch.load(path, map_location=map_location)
        self.load_state_dict(checkpoint["model_state_dict"])

        if load_optimizer and "optimizer_state_dict" in checkpoint:
            self.optimizer.load_state_dict(checkpoint["optimizer_state_dict"])

        return checkpoint