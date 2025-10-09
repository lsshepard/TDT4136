from copy import deepcopy

State = tuple[int, list[list[int | None]]]  # Tuple of player (whose turn it is),
                                            # and board
Action = tuple[int, int]  # Where to place the player's piece

utility_call_count = 0

class Game:
    def initial_state(self) -> State:
        return (0, [[None, None, None], [None, None, None], [None, None, None]])

    def to_move(self, state: State) -> int:
        player_index, _ = state
        return player_index

    def actions(self, state: State) -> list[Action]:
        _, board = state
        actions = []
        for row in range(3):
            for col in range(3):
                if board[row][col] is None:
                    actions.append((row, col))
        return actions

    def result(self, state: State, action: Action) -> State:
        _, board = state
        row, col = action
        next_board = deepcopy(board)
        next_board[row][col] = self.to_move(state)
        return (self.to_move(state) + 1) % 2, next_board

    def is_winner(self, state: State, player: int) -> bool:
        _, board = state
        for row in range(3):
            if all(board[row][col] == player for col in range(3)):
                return True
        for col in range(3):
            if all(board[row][col] == player for row in range(3)):
                return True
        if all(board[i][i] == player for i in range(3)):
            return True
        return all(board[i][2 - i] == player for i in range(3))

    def is_terminal(self, state: State) -> bool:
        _, board = state
        if self.is_winner(state, (self.to_move(state) + 1) % 2):
            return True
        return all(board[row][col] is not None for row in range(3) for col in range(3))

    def utility(self, state, player):
        global utility_call_count
        utility_call_count += 1

        assert self.is_terminal(state)
        if self.is_winner(state, player):
            return 1
        if self.is_winner(state, (player + 1) % 2):
            return -1
        return 0

    def print(self, state: State):
        _, board = state
        print()
        for row in range(3):
            cells = [
                ' ' if board[row][col] is None else 'x' if board[row][col] == 0 else 'o'
                for col in range(3)
            ]
            print(f' {cells[0]} | {cells[1]} | {cells[2]}')
            if row < 2:
                print('---+---+---')
        print()
        if self.is_terminal(state):
            if self.utility(state, 0) > 0:
                print(f'P1 won')
            elif self.utility(state, 1) > 0:
                print(f'P2 won')
            else:
                print('The game is a draw')
        else:
            print(f'It is P{self.to_move(state)+1}\'s turn to move')



def minimax_search(game: Game, state: State) -> (Action | None, int):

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
                alpha = min(alpha, v)
                if v > beta: return move, v
        return move, v

def min_value(game: Game, state: State, alpha: int, beta: int) -> (Action, int):
        if game.is_terminal(state):
            return None, game.utility(state, 1)
        v = float('infinity')
        move = None
        for a in game.actions(state):
            _, v2 = min_value(game, game.result(state, a), alpha, beta)
            if v2 < v:
                v = v2
                move = a
                beta = max(beta, v)
                if v < alpha: return move, v
        return move, v

def alpha_beta_search(game, state) -> (Action, int):
    return max_value(game, state, float('-infinity'), float('infinity'))


game = Game()

state = game.initial_state()
game.print(state)
while not game.is_terminal(state):
    player = game.to_move(state)
    action, _ = alpha_beta_search(game, state) # The player whose turn it is
                                         # is the MAX player
    print(f'P{player+1}\'s action: {action}')
    assert action is not None
    state = game.result(state, action)
    game.print(state)

print('UTILITY CALL COUNT:', utility_call_count)