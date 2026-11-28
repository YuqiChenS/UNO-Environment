'''
An approximate Q-learning agent. It scores each action as the weighted sum of
the same features the heuristic agent uses, and picks the highest score. Updates
weight of features from error of approximate Q value and TD difference.
'''
import copy
import csv
import os
import random
from collections import Counter

from uno.utils import ROOT_PATH
from .heuristic_agent import build_features

HEURISTIC_WEIGHTS = [0.1, 0.1, 0.1, 0.3, 0.1, 0, 0, 0, 0]
DATA_PATH = os.path.join(ROOT_PATH, 'data')
HAND_SIZE_SCALE = 10


def build_position_features(state, opp_hand_size):
    hand_size = len(state['hand'])
    opp_one_card = 1 if opp_hand_size == 1 else 0
    return (1, hand_size / HAND_SIZE_SCALE, opp_hand_size / HAND_SIZE_SCALE, opp_one_card)


class QLearningAgent:

    def __init__(self, seed=None, num_players=2, weights_path=None, training=False):
        self.rng = random.Random(seed)
        self.name = "Q Learning Agent"
        if weights_path is None:
            weights_path = os.path.join(DATA_PATH, f'weights_{num_players}.csv')
        self.weights_path = weights_path
        self.training = training
        self.alpha = 0.001
        self.gamma = 1
        self.epsilon = 0.1
        self.prev_features = None
        self.num_players = num_players

        is_new_file = not os.path.exists(weights_path)
        if is_new_file:
            self.weights = copy.deepcopy(HEURISTIC_WEIGHTS)
            with open(weights_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['color_gain', 'card_loss', 'attack_danger', 'special_card_cost', 'draw_value',
                                 'constant', 'hand_size', 'opp_hand_size', 'opp_one_card'])
                writer.writerow(self.weights)
        else:
            with open(weights_path, newline='') as f:
                rows = list(csv.reader(f))
            self.weights = [float(w) for w in rows[-1]]

    def step(self, state):
        legal_actions = state['legal_actions']
        card_actions = [a for a in legal_actions if a not in ('draw', 'keep')]
        normal_actions = [a for a in card_actions if 'wild' not in a]
        hand_colors = [c.split('-')[0] for c in state['hand'] if 'wild' not in c]
        hand_color_counts = Counter(hand_colors)
        opp_idx = (state['current_player'] + state['direction']) % state['num_players']
        opp_hand_size = state['num_cards'][opp_idx]

        position_features = build_position_features(state, opp_hand_size)
        features_list = []
        scores = []
        for a in legal_actions:
            action_features = build_features(a, state, hand_color_counts, opp_hand_size, len(normal_actions))
            features = action_features + position_features
            features_list.append(features)
            scores.append(self.score(features))

        idx = scores.index(max(scores))
        if self.training:
            if self.prev_features is not None:
                self.update(0, max(scores))
            if self.rng.random() < self.epsilon:
                idx = self.rng.randrange(len(legal_actions))
            self.prev_features = features_list[idx]

        return legal_actions[idx]

    def score(self, features):
        score = 0
        for i in range(len(features)):
            score += self.weights[i] * features[i]
        return score

    def update(self, reward, next_value):
        diff = reward + self.gamma * next_value - self.score(self.prev_features)
        for i in range(len(self.weights)):
            self.weights[i] += self.alpha * diff * self.prev_features[i]

    def end_game(self, reward):
        if self.prev_features is not None:
            self.update(reward, 0)
        self.prev_features = None

    def save_weights(self):
        with open(self.weights_path, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(self.weights)
