Game, State, Action = any, any, any

def max_value(game: Game, state: State, alpha: int, beta: int) -> (Action, int):
        if game.is_terminal(state):
            return None, game.utility(state, 0)
        v = float('-infinity')
        move = None
        for a in game.actions(state):
            _, v2 = min_value(game, game.result(state, a), alpha, beta)
            if v2 > v:
                v = v2
                move = a
            alpha = max(alpha, v)
            if v >= beta: return move, v
        return move, v

def min_value(game: Game, state: State, alpha: int, beta: int) -> (Action, int):
        if game.is_terminal(state):
            return None, game.utility(state, 0)
        v = float('infinity')
        move = None
        for a in game.actions(state):
            _, v2 = max_value(game, game.result(state, a), alpha, beta)
            if v2 < v:
                v = v2
                move = a
            beta = min(beta, v)
            if v <= alpha: return move, v
        return move, v

def alpha_beta_search(game, state) -> (Action, int):
    if game.to_move(state) == 0:
        return max_value(game, state, float('-infinity'), float('infinity'))
    else:
        return min_value(game, state, float('-infinity'), float('infinity'))