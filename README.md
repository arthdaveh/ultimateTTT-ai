# ultimate-ttt-ai

My friend introduced me to this game during finals week.  
We spent an hour playing it on a whiteboard and I lost.  
So I built an AI, and now I lose to that too.

Ultimate Tic-Tac-Toe is a recursive strategic variant where the board is a 3x3 grid of smaller 3x3 boards. Every move you make determines which mini-board your opponent has to play in next. You win three mini-boards in a row to win the whole game. The state space is around 10³⁰, which might possibly maybe be exponentially larger than standard TTT, could be wrong tho.

Where you play in a mini-board determines which mini-board your opponent is locked into next. So every move has two consequences: what it does inside that mini-board, and which board it forces your opponent into next. That tradeoff between playing what's good now vs. good in the long run vs. controlling where your opponent goes is what gives the game that real strategic depth.

This is a fully playable implementation with a local multiplayer mode and an AI opponent powered by Minimax + Alpha-Beta Pruning.

---

## Preview

<p align="center">
  <img src="media/menu.png" width="280"/>
  &nbsp;&nbsp;
  <img src="media/difficulty.png" width="280"/>
  &nbsp;&nbsp;
  <img src="media/game.png" width="280"/>
</p>

---

## How to run it

```bash
pip install pygame
python main.py
```

also you can use **R** to return to the menu anytime and **Z** to undo a move.

---

## How the AI Works

The AI uses **Minimax with Alpha-Beta Pruning** which is the standard approach for two-player zero-sum games. On top of that I added move ordering and a transposition table, both of which make a big difference in how deep the search can go within the time budget.

### Minimax + Alpha-Beta

The basic idea is that the AI assumes both players play optimally (best case). Assume that the AI's job is to maximize its score and the opponent's is to minimize it. It recursively explores all possible moves, maximizing its own score and minimizing the opponent's. And then chooses the move which has the highest gross score. Alpha-beta pruning cuts off branches that can't possibly affect the final decision, which dramatically reduces the number of nodes evaluated.

```python
def minimax(state, depth, alpha, beta, ply=0):
    is_term, val = terminal_value(state, ply)
    if is_term:
        return None, val
    if depth == 0:
        return None, evaluate(state)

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
                best_move = (b, c)
            alpha = max(alpha, best_score)
            if beta <= alpha:
                break  # prune
    else:
        best_score = INF
        for b, c in moves:
            do.apply_move(state, b, c, HUMAN)
            _, child_score = minimax(state, depth - 1, alpha, beta, ply + 1)
            do.undo_move(state)
            if child_score < best_score:
                best_score = child_score
                best_move = (b, c)
            beta = min(beta, best_score)
            if beta <= alpha:
                break  # prune

    return best_move, best_score
```

### Move Ordering

Alpha-beta only prunes well if good moves are searched first. So before expanding any node, every legal move gets a heuristic priority score. So game winning moves go first, then mini-board wins, blocks, then positional stuff. Searching in this order causes way more cutoffs, which effectively doubles the depth we can reach for the same compute.

```python
def _move_priority(state, b, c):
    score = 0
    player, opponent = state.current_turn, -state.current_turn

    cells = state.boards[b][:]
    cells[c] = player
    if do.check_win(cells) == player:
        test_main = state.main_board[:]
        test_main[b] = player
        score += 10_000 if do.check_win(test_main) == player else 500

    cells_opp = state.boards[b][:]
    cells_opp[c] = opponent
    if do.check_win(cells_opp) == opponent:
        score += 300

    if c == 4:              score += 15   # center of mini-board
    elif c in _CORNERS:     score += 8
    else:                   score += 3

    if b == 4:              score += 10   # center mini-board on macro grid
    elif b in _CORNERS:     score += 5

    # penalise sending opponent to a useful board
    if state.main_board[c] == 0 and not do.board_full(state.boards[c]):
        if c == 4:          score -= 8
    else:
        score -= 12         # opponent gets free choice — bad for us

    return score
```

### Transposition Table

The same board position can be reached through different sequences of moves. Without caching, the AI re-evaluates those positions from scratch every time. The transposition table stores `(depth_searched, score, best_move)` keyed by the full board state, and skips re-computation when we've already searched that position at least as deep.

### Heuristic Evaluation

For non-terminal states the evaluation has two layers:

**Macro (meta-board level)** — looks at claimed mini-boards, open two-in-a-rows, and one-in-a-rows across the 3x3 meta-board. This captures high-level strategic control.

**Micro (per mini-board)** — for each active mini-board, scores line patterns, fork opportunities, and center/corner ownership. The forced mini-board (the one the current player is constrained to) gets extra weight since it's the most immediately relevant.

### Depth-Adjusted Terminal Scores

A win sooner scores higher than a win later. Without this, the AI has no preference between winning in 1 move vs 10 moves once the outcome is decided in the search tree, which kinda leads to weird drifting behavior. Subtracting the ply from `INF` fixes it.

---

## Files

```
main.py        — game loop, input, menu
game_rules.py  — state representation, move application, undo, win detection
ai.py          — minimax, move ordering, transposition table, evaluation
view.py        — rendering
```
