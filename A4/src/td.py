import numpy as np
from tqdm import tqdm
from .discretize import quantize_state, quantize_action
from dm_control.rl.control import Environment

# Initialize the Q-table with dimensions corresponding to each discretized state variable.
def initialize_q_table(state_bins: dict, action_bins: list) -> np.ndarray:
    """
    Initialize the Q-table with dimensions corresponding to each discretized state variable.

    Args:
        state_bins (dict): The discretized bins for each state variable.
        action_bins (list): The discrete actions available.

    Returns:
        np.ndarray: A Q-table initialized to zeros with dimensions matching the state and action space.
    """
    dims = []
    for bin_list in state_bins.values():
        for bins in bin_list:
            dims.append(len(bins) + 1)
    q_table = np.zeros(tuple(dims)+(len(action_bins),))
    return q_table
    


# TD Learning algorithm
def td_learning(env: Environment, num_episodes: int, alpha: float, gamma: float, epsilon: float, state_bins: dict, action_bins: list, q_table:np.ndarray=None) -> tuple:
    """
    TD Learning algorithm for the given environment.

    Args:
        env (Environment): The environment to train on.
        num_episodes (int): The number of episodes to train.
        alpha (float): The learning rate. 
        gamma (float): The discount factor.
        epsilon (float): The exploration rate.
        state_bins (dict): The discretized bins for each state variable.
        action_bins (list): The discrete actions available.
        q_table (np.ndarray): The Q-table to start with. If None, initialize a new Q-table.

    Returns:
        tuple: The trained Q-table and the list of total rewards per episode.
    """
    if q_table is None:
        q_table = initialize_q_table(state_bins, action_bins)
        
    rewards = []

    for episode in tqdm(range(num_episodes), desc="Training Episodes"):
        # reset env
        time_step = env.reset()
        state = quantize_state(time_step.observation, state_bins)
        total_reward = 0 

        while not time_step.last():

        # run the episode
            # select action
            if np.random.random() < epsilon:
                action_idx = np.random.randint(len(action_bins))
            else:
                action_idx = np.argmax(q_table[state])
            # take action

            action = np.array([action_bins[action_idx]])
            time_step = env.step(action)
            # quantize the next state
            next_state = quantize_state(time_step.observation, state_bins)
            reward = time_step.reward 
            total_reward += reward
            # update Q-table
            if time_step.last():
                target = reward
            else:
                target = reward + gamma * np.max(q_table[next_state])

            q_table[state + (action_idx,)] += alpha * (target - q_table[state + (action_idx,)])
            # if it is the last timestep, break
            state = next_state
        # keep track of the reward
        rewards.append(total_reward)
        
    return q_table, rewards


def greedy_policy(q_table: np.ndarray) -> callable:
    """
    Define a greedy policy based on the Q-table.    

    Args:
        q_table (np.ndarray): The Q-table from which to derive the policy.

    Returns:
        callable: A function that takes a state and returns the best action. 
    """
    def policy(state):
        return np.argmax(q_table[state])
    return policy