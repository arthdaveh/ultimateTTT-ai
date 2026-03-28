import game_rules as do

AI = -1
HUMAN = 1
INF = 10**9

W_CLAIM = 30
W_TWO   = 10
W_ONE   =  2

WM_TWO         = 3
WM_ONE         = 1
WM_FORK        = 8
POS_CENTER     = 2
POS_CORNER     = 1
MICRO_FORCED_MULT = 1.5
MICRO_SCALE    = 1.0

_tt: dict = {}

def _clear_tt():
    _tt.clear()

def _state_key(state):
    return (
        tuple(tuple(b) for b in state.boards),
        tuple(state.main_board),
        state.forced_board,
        state.current_turn,
    )

_CORNERS = frozenset((0, 2, 6, 8))


def terminal_value(state, ply: int = 0):
    win = do.check_win(state.main_board)
    if win == AI:
        return True, INF - ply
    if win == HUMAN:
        return True, -(INF - ply)
    if do.all_mini_boards_done(state):
        return True, 0
    return False, 0


def _legal_moves(state):
    moves = []
    for b in do.playable_boards_list(state):
        for c in range(9):
            if state.boards[b][c] == 0:
                moves.append((b, c))
    return moves


def _move_priority(state, b: int, c: int) -> int:
    score = 0
    player   = state.current_turn
    opponent = -player

    cells = state.boards[b][:]
    cells[c] = player
    mini_result = do.check_win(cells)

    if mini_result == player:
        test_main = state.main_board[:]
        test_main[b] = player
        if do.check_win(test_main) == player:
            score += 10_000
        else:
            score += 500

    cells_opp = state.boards[b][:]
    cells_opp[c] = opponent
    if do.check_win(cells_opp) == opponent:
        score += 300

    if c == 4:
        score += 15
    elif c in _CORNERS:
        score += 8
    else:
        score += 3

    if b == 4:
        score += 10
    elif b in _CORNERS:
        score += 5

    next_b = c
    if state.main_board[next_b] == 0 and not do.board_full(state.boards[next_b]):
        if next_b == 4:
            score -= 8
        elif next_b in _CORNERS:
            score -= 3
    else:
        score -= 12

    return score


def _ordered_moves(state):
    moves = _legal_moves(state)
    moves.sort(key=lambda m: _move_priority(state, m[0], m[1]), reverse=True)
    return moves


def _eval_macro(state) -> float:
    main_board = state.main_board

    ai_claimed  = sum(1 for v in main_board if v == AI)
    hum_claimed = sum(1 for v in main_board if v == HUMAN)
    score = W_CLAIM * (ai_claimed - hum_claimed)

    ai_two = hum_two = ai_one = hum_one = 0
    for a, b, c in do.WIN_LINES:
        line  = (main_board[a], main_board[b], main_board[c])
        empty = line.count(0)
        ai_n  = line.count(AI)
        hum_n = line.count(HUMAN)
        if ai_n and hum_n:
            continue
        if ai_n == 2 and empty == 1:  ai_two  += 1
        if hum_n == 2 and empty == 1: hum_two += 1
        if ai_n == 1 and empty == 2:  ai_one  += 1
        if hum_n == 1 and empty == 2: hum_one += 1

    score += W_TWO * (ai_two - hum_two)
    score += W_ONE * (ai_one - hum_one)
    return score


def _score_micro(cells: list) -> float:
    ai_two = hum_two = ai_one = hum_one = 0

    for a, b, c in do.WIN_LINES:
        line  = (cells[a], cells[b], cells[c])
        empty = line.count(0)
        ai_n  = line.count(AI)
        hum_n = line.count(HUMAN)
        if ai_n and hum_n:
            continue
        if ai_n == 2 and empty == 1:  ai_two  += 1
        if hum_n == 2 and empty == 1: hum_two += 1
        if ai_n == 1 and empty == 2:  ai_one  += 1
        if hum_n == 1 and empty == 2: hum_one += 1

    def _has_fork(player):
        for idx in range(9):
            if cells[idx] != 0:
                continue
            cells[idx] = player
            count = sum(
                1 for a, b, c in do.WIN_LINES
                if cells[a] == cells[b] == player and cells[c] == 0
                or cells[a] == cells[c] == player and cells[b] == 0
                or cells[b] == cells[c] == player and cells[a] == 0
            )
            cells[idx] = 0
            if count >= 2:
                return True
        return False

    ai_fork  = 1 if _has_fork(AI)    else 0
    hum_fork = 1 if _has_fork(HUMAN) else 0

    pos = 0
    if cells[4] == AI:       pos += POS_CENTER
    elif cells[4] == HUMAN:  pos -= POS_CENTER
    for k in _CORNERS:
        if cells[k] == AI:       pos += POS_CORNER
        elif cells[k] == HUMAN:  pos -= POS_CORNER

    return (
        WM_TWO  * (ai_two  - hum_two)  +
        WM_ONE  * (ai_one  - hum_one)  +
        WM_FORK * (ai_fork - hum_fork) +
        pos
    )


def _eval_micro(state) -> float:
    total = 0.0
    fb = state.forced_board
    for i in range(9):
        if state.main_board[i] != 0 or do.board_full(state.boards[i]):
            continue
        m = _score_micro(state.boards[i])
        if fb is not None and i == fb:
            m *= MICRO_FORCED_MULT
        total += m
    return total


def evaluate(state) -> float:
    is_term, score = terminal_value(state)
    if is_term:
        return score
    return _eval_macro(state) + MICRO_SCALE * _eval_micro(state)


def minimax(state, depth: int, alpha: float, beta: float, ply: int = 0):
    is_term, val = terminal_value(state, ply)
    if is_term:
        return None, val
    if depth == 0:
        return None, evaluate(state)

    key = _state_key(state)
    if key in _tt:
        tt_depth, tt_score, tt_move = _tt[key]
        if tt_depth >= depth:
            return tt_move, tt_score

    moves = _ordered_moves(state)
    best_move = moves[0] if moves else None

    if state.current_turn == AI:
        best_score = -INF
        for b, c in moves:
            do.apply_move(state, b, c, AI)
            _, child_score = minimax(state, depth - 1, alpha, beta, ply + 1)
            do.undo_move(state)

            if child_score > best_score:
                best_score = child_score
                best_move  = (b, c)

            alpha = max(alpha, best_score)
            if beta <= alpha:
                break

    else:
        best_score = INF
        for b, c in moves:
            do.apply_move(state, b, c, HUMAN)
            _, child_score = minimax(state, depth - 1, alpha, beta, ply + 1)
            do.undo_move(state)

            if child_score < best_score:
                best_score = child_score
                best_move  = (b, c)

            beta = min(beta, best_score)
            if beta <= alpha:
                break

    if alpha < best_score < beta:
        _tt[key] = (depth, best_score, best_move)

    return best_move, best_score


def best_move_minimax(state, depth: int = 3):
    _clear_tt()
    return minimax(state, depth, -INF, INF)