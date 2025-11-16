import random
import chess
import heapq

# ===========================
# EASY = random
# HARD = A* search
# ===========================

def select_move(board, mode="easy"):
    if mode == "easy":
        return random.choice(list(board.legal_moves))
    elif mode == "hard":
        return a_star_move(board)
    else:  # fallback minimax nếu cần
        return random.choice(list(board.legal_moves))


# ===========================
#        A* SEARCH
# ===========================

def a_star_move(board):
    moves = list(board.legal_moves)
    if not moves:
        return None

    best_f = -999999
    best_move = random.choice(moves)

    for move in moves:
        board.push(move)

        g = 1                      # cost = depth 1
        h = evaluate_board(board)  # heuristic
        f = g + h

        if f > best_f:
            best_f = f
            best_move = move

        board.pop()

    return best_move


# ===========================
# BOARD EVALUATION
# ===========================

def evaluate_board(board):
    values = {
        'P': 1, 'N': 3, 'B': 3, 'R': 5, 'Q': 9, 'K': 1000,
        'p': -1, 'n': -3, 'b': -3, 'r': -5, 'q': -9, 'k': -1000
    }
    score = 0
    for piece in board.board_fen():
        if piece.isalpha():
            score += values.get(piece, 0)
    return score
