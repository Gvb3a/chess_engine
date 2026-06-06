CENTER_BONUS = 10
EXTENDED_CENTER_BONUS = 5
DEVELOPMENT_BONUS = 15
ROOK_OPEN_FILE_BONUS = 30
ROOK_SEMIOPEN_FILE_BONUS = 15
LONG_DIAGONAL_BISHOP_BONUS = 20
MOBILITY_BONUS = 2


def evaluate_board(board):
    score = 0

    for piece in board.get_all_pieces():
        if piece.color == 'white':
            score += piece.value
        else:
            score -= piece.value

    return score//100

