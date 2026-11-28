''' UnoHumanAgent and UnoRandomAgent work with uno.match.
RandomAgent is rlcard's, unchanged; it needs an rlcard-style env, so it can't play through match.
'''
from .human_agent import UnoHumanAgent
from .random_agent import RandomAgent, UnoRandomAgent
from .rule_based_agent import RuleBasedAgent
from .heuristic_agent import HeuristicAgent
from .q_learning_agent import QLearningAgent
