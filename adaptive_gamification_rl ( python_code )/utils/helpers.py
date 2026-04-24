import random
from typing import Optional, Dict, Any

import numpy as np
import torch


def set_seed(
    seed: Optional[int] = 42,
    deterministic_torch: bool = True,
    verbose: bool = True,
) -> Dict[str, Any]:
    """
    Set random seeds for reproducibility.

    Notes:
    - This function seeds Python, NumPy, and PyTorch.
    - When deterministic_torch=True, it also attempts to enable more
      deterministic PyTorch behavior where supported.
    - Full bitwise reproducibility is still subject to backend, hardware,
      and operator support constraints.

    Args:
        seed:
            Integer seed value. If None, no seed is enforced.
        deterministic_torch:
            If True, enables more deterministic PyTorch behavior where possible.
        verbose:
            If True, prints a warning when seed is None.

    Returns:
        Dict describing the applied reproducibility settings.
    """
    info = {
        "seed": None,
        "deterministic_torch_requested": bool(deterministic_torch),
        "cuda_available": bool(torch.cuda.is_available()),
        "torch_deterministic_algorithms_enabled": False,
    }

    if seed is None:
        if verbose:
            print("⚠️ Seed is None. Reproducibility is not enforced.")
        return info

    seed = int(seed)

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)

    if deterministic_torch:
        try:
            torch.backends.cudnn.deterministic = True
            torch.backends.cudnn.benchmark = False
        except Exception:
            pass

        try:
            torch.use_deterministic_algorithms(True)
            info["torch_deterministic_algorithms_enabled"] = True
        except Exception:
            # Some operations / versions may not fully support this.
            info["torch_deterministic_algorithms_enabled"] = False

    info["seed"] = seed
    return info


def get_device(device_name: Optional[str] = "cpu") -> torch.device:
    """
    Resolve a torch.device from a user/config string.

    Supported examples:
    - "cpu"
    - "cuda"
    - "cuda:0"
    - "auto"  -> uses CUDA if available, else CPU
    """
    if device_name is None:
        return torch.device("cpu")

    device_name = str(device_name).lower().strip()

    if device_name == "auto":
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")

    if device_name.startswith("cuda") and not torch.cuda.is_available():
        return torch.device("cpu")

    return torch.device(device_name)