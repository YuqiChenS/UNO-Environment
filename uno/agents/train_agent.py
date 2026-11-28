''' Train the Q-learning agent against the heuristic agent.
'''
import argparse

from uno import match
from uno.agents import QLearningAgent, HeuristicAgent


NUM_GAMES = 10000
LOG_INTERVAL = 100
PRINT_INTERVAL = 1000


def train(num_players, num_games, weights_path=None):
    q_agent = QLearningAgent(seed=0, num_players=num_players, weights_path=weights_path, training=True)
    wins = 0
    for seed in range(num_games):
        q_player_id = seed % num_players
        agents = [HeuristicAgent(seed) for _ in range(num_players)]
        agents[q_player_id] = q_agent
        result = match(agents, seed=seed)

        reward = 0
        if result['winner'] == q_player_id:
            reward = 1
            wins += 1
        elif result['winner'] is not None:
            reward = -1
        q_agent.end_game(reward)

        if (seed + 1) % LOG_INTERVAL == 0:
            q_agent.save_weights()

        if (seed + 1) % PRINT_INTERVAL == 0:
            weights = [round(w, 3) for w in q_agent.weights]
            print(f'Games {seed + 1}; Win rate in last {PRINT_INTERVAL}: {wins / PRINT_INTERVAL:.3f}; Weights: {weights}')
            wins = 0


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--player', type=int, default=2)
    parser.add_argument('--games', type=int, default=NUM_GAMES)
    args = parser.parse_args()
    train(args.player, args.games)


if __name__ == "__main__":
    main()
