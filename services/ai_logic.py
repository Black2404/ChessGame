import random
import chess

def select_move(board, mode="easy"):
    if mode == "easy":
        return random.choice(list(board.legal_moves))
    else:  # simple minimax depth 2
        best_move = None
        best_score = -9999
        for move in board.legal_moves:
            board.push(move)
            score = -evaluate_position(board, 2, False)
            board.pop()
            if score > best_score:
                best_score = score
                best_move = move
        return best_move or random.choice(list(board.legal_moves))

def evaluate_position(board, depth, maximizing):
    if depth == 0 or board.is_game_over():
        return evaluate_board(board)
    moves = list(board.legal_moves)
    if maximizing:
        value = -9999
        for move in moves:
            board.push(move)
            value = max(value, evaluate_position(board, depth-1, False))
            board.pop()
        return value
    else:
        value = 9999
        for move in moves:
            board.push(move)
            value = min(value, evaluate_position(board, depth-1, True))
            board.pop()
        return value

def evaluate_board(board):
    values = {'P':1,'N':3,'B':3,'R':5,'Q':9,'K':1000,
              'p':-1,'n':-3,'b':-3,'r':-5,'q':-9,'k':-1000}
    return sum(values.get(str(piece),0) for piece in board.board_fen() if piece.isalpha())
