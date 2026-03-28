class State:

    def __init__(self) -> None:
        self.boards = [[0 for c in range(9)] for b in range(9)]
        self.current_turn = 1    
        self.main_board = [0] * 9
        self.forced_board = None  
        self.game_over = False
        self.game_result = 0
        self.move_stack = []


WIN_LINES = [
    (0,1,2),(3,4,5),(6,7,8),
    (0,3,6),(1,4,7),(2,5,8),
    (0,4,8),(2,4,6)]


def board_full(arr):
    return all(v != 0 for v in arr)

def check_win(arr):
    for a,b,c in WIN_LINES:
        s = arr[a] + arr[b] + arr[c]
        if s == 3:   return 1
        if s == -3:  return -1
    return 0

def new_game():
    return State()

def mini_board_done(s, i):
    return (s.main_board[i] != 0) or board_full(s.boards[i])

def playable_boards_list(s):
    if s.forced_board is not None:
        if s.main_board[s.forced_board] == 0 and not board_full(s.boards[s.forced_board]):
            return [s.forced_board]
    return [i for i in range(9) if s.main_board[i] == 0 and not board_full(s.boards[i])]

def all_mini_boards_done(s):
    return all(mini_board_done(s, i) for i in range(9))

def check_game_over(s):
    if s.game_over:
        return
    winner = check_win(s.main_board)
    if winner != 0:
        s.game_result = winner
        s.game_over = True
        return
    if all_mini_boards_done(s):
        s.game_over = True
        s.game_result = 0

def reset_game(s):
    s.current_turn = 1
    s.forced_board = None
    s.game_over = False
    s.game_result = 0
    s.boards[:] = [[0]*9 for _ in range(9)]
    s.main_board[:] = [0]*9

def undo_move(s):
    if s.move_stack:
        b, c, player, prev_forced, prev_main_val = s.move_stack.pop()
        s.boards[b][c] = 0
        s.main_board[b] = prev_main_val
        s.forced_board = prev_forced
        s.current_turn = player
        s.game_over = False
        s.game_result = 0

def is_legal_move(s, board_idx, cell_idx) -> bool:
    if s.forced_board is not None and board_idx != s.forced_board:
        if s.main_board[s.forced_board] == 0 and not board_full(s.boards[s.forced_board]):
            return False
    if s.main_board[board_idx] != 0:
        return False
    return s.boards[board_idx][cell_idx] == 0

def apply_move(s, board_idx, cell_idx, player):
    assert player == s.current_turn

    s.move_stack.append((board_idx, cell_idx, s.current_turn, s.forced_board, s.main_board[board_idx]))

    s.boards[board_idx][cell_idx] = player

    w = check_win(s.boards[board_idx])
    if w != 0:
        s.main_board[board_idx] = w

    # next forced board = cell we just played in
    target = cell_idx
    if s.main_board[target] == 0 and not board_full(s.boards[target]):
        s.forced_board = target
    else:
        s.forced_board = None  # free move

    s.current_turn *= -1