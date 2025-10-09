import math

def minimax_search(game, state) -> (any, int):

    if game.is_terminal(state):
        return None, game.utility(state, 0)

    is_max_turn = game.to_move(state) == 0
    best_utility = float('-infinity') if is_max_turn else float('infinity')
    utility_comparitor = (lambda x, y: x>y) if is_max_turn else (lambda x, y: x<y)

    best_action = None

    for a in game.actions(state):
        (_, u) = minimax_search(game, game.result(state, a))
        if utility_comparitor(u, best_utility):
            best_utility = u
            best_action = a

    return best_action, best_utility