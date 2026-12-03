import numpy as np


# Quantize the state space and action space
def quantize_state(state: dict, state_bins: dict) -> tuple:
    """
    
    Given the state and the bins for each state variable, quantize the state space.

    Args:
        state (dict): The state to be quantized.
        state_bins (dict): The bins used for quantizing each dimension of the state.

    Returns:
        tuple: The quantized representation of the state.
    """
    quantized = []

    for key, val in state.items():
        for v, bins in zip(val, state_bins[key]):
            idx = int(np.digitize(v, bins)-1)
            idx = np.clip(idx, 0, len(bins) - 1)
            quantized.append(idx)

    return tuple(quantized)

def quantize_action(action: float, bins: list) -> int:
    """
    Quantize the action based on the provided bins. 
    """
    diff = np.array(bins) - action 
    pos_diff = np.abs(diff)
    return int(np.argmin(pos_diff))


