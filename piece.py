from typing import Literal

PIECE_VALUE = {
    'King': 0,
    'Pawn': 100,
    'Knight': 300,
    'Bishop': 300, 
    'Rook': 500,
    'Queen': 900,
}
# я буду использовать шахматный материал умноженный на 100
# мат лучше отдельно обрабатыать, поэтому ценность короля 0
# stockfish использует следующее распределение: 0, 208 (1.00), 781 (3.75), 825 (3.97), 1276 (6.13), 2538 (12.20)

class Piece:
    value: int = 0
    name: str = ''
    def __init__(self, color, x, y):
        if color not in ('white', 'black'):
            raise ValueError("Color must be white or black")
        if not 0 <= x <= 7 or not 0 <= y <= 7:
            raise ValueError('Piece position is outside the board')
        self.color = color
        self.x = x
        self.y = y
        self.has_moved = False

    def get_position(self):
        return self.x, self.y

    def set_position(self, x, y):
        self.x = x
        self.y = y

    def is_own(self, other_piece) -> bool:
        if other_piece is None:
            return False
        return self.color == other_piece.color

    def is_enemy(self, other_piece) -> bool:
        if other_piece is None:
            return False
        return self.color != other_piece.color

    def can_move_to(self, board, x, y) -> bool:
        if not board.is_inside(x, y):
            return False
        togo_piece = board.get_piece(x, y)
        return togo_piece is None or self.is_enemy(togo_piece)

    def get_sliding_moves(self, board, directions) -> list:  # нужно для вычеслений ходов ферзя, ладьи, слона
        moves = []
        for dx, dy in directions:
            x = self.x + dx
            y = self.y + dy
            while board.is_inside(x, y):
                piece = board.get_piece(x, y)
                if self.is_own(piece):
                    break
                elif self.is_enemy(piece):
                    moves.append((x, y))
                    break
                else:
                    moves.append((x, y))
                    x += dx
                    y += dy

        return moves

    def get_pseudo_moves(self, board, attacks_only: bool = False) -> list: # attacks_only - чисто переменная для пешки, чтобы мы могли считать шаги
        return []

    def get_direction(self) -> int:
        return -1 if self.color == 'white' else 1



class King(Piece):
    name = 'King'
    value = PIECE_VALUE[name]
    def get_pseudo_moves(self, board, attacks_only = False) -> list:
        moves = []
        directions = [
            (-1, -1), (0, -1), (1, -1),
            (-1, 0),           (1, 0),
            (-1, 1),  (0, 1),  (1, 1),
        ]

        for dx, dy in directions:
            x = self.x + dx
            y = self.y + dy
            if self.can_move_to(board, x, y):
                moves.append((x, y))
 
        return moves


class Queen(Piece):
    name = 'Queen'
    value = PIECE_VALUE[name]
    def get_pseudo_moves(self, board, attacks_only = False) -> list:
        directions = [
            (-1, -1), (0, -1), (1, -1),
            (-1, 0),           (1, 0),
            (-1, 1),  (0, 1),  (1, 1),
        ]
        return self.get_sliding_moves(board, directions)


class Rook(Piece):
    name = 'Rook'
    value = PIECE_VALUE[name]
    def get_pseudo_moves(self, board, attacks_only = False) -> list:
        directions = [
                      (0, -1),
            (-1, 0),           (1, 0),
                      (0, 1),
        ]
        return self.get_sliding_moves(board, directions)


class Bishop(Piece):
    name = 'Bishop'
    value = PIECE_VALUE[name]
    def get_pseudo_moves(self, board, attacks_only = False) -> list:
        directions = [
            (-1, -1),          (1, -1),

            (-1, 1),           (1, 1),
        ]
        return self.get_sliding_moves(board, directions)


class Knight(Piece):
    name = 'Knight'
    value = PIECE_VALUE[name]
    def get_pseudo_moves(self, board, attacks_only = False) -> list:
        moves = []
        jumps = [
                    (-1, -2),          (1, -2),

          (-2, -1),                              (2, -1),


          (-2,  1),                              (2,  1),

                    (-1,  2),          (1,  2),
        ]

        for dx, dy in jumps:
            x = self.x + dx
            y = self.y + dy
            if self.can_move_to(board, x, y):
                moves.append((x, y))

        return moves


class Pawn(Piece):
    name = 'Pawn'
    value = PIECE_VALUE[name]
    def get_pseudo_moves(self, board, attacks_only = False) -> list:
        moves = []
        x, y, direction = self.x, self.y, self.get_direction()

        if not attacks_only:
            if board.is_inside(x, y + direction) and board.is_empty(x, y + direction):
                moves.append((x, y + direction))
                if not self.has_moved and board.is_inside(x, y+2*direction) and board.is_empty(x, y+2*direction):
                    moves.append((x, y+2*direction))

        for i in (-1, 1):
            if board.is_inside(x+i, y+direction) and board.is_enemy_piece(x+i, y+direction, self.color):
                moves.append((x+i, y+direction))

        return moves


SYMBOLS = {
    'King': {'white_symbol': '♔', 'black_symbol': '♚', 'white_letter': 'K', 'black_letter': 'k'},
    'Queen': {'white_symbol': '♕', 'black_symbol': '♛', 'white_letter': 'Q', 'black_letter': 'q'},
    'Rook': {'white_symbol': '♖', 'black_symbol': '♜', 'white_letter': 'R', 'black_letter': 'r'},
    'Bishop': {'white_symbol': '♗', 'black_symbol': '♝', 'white_letter': 'B', 'black_letter': 'b'},
    'Knight': {'white_symbol': '♘', 'black_symbol': '♞', 'white_letter': 'N', 'black_letter': 'n'},
    'Pawn': {'white_symbol': '♙', 'black_symbol': '♟', 'white_letter': 'P', 'black_letter': 'p'},
}
def get_piece_view(piece, view_mode: Literal['symbol', 'letter'], empty_square: str = '·', invert_colors: bool = False) -> str:
    if piece is None:
        return empty_square
    piece_name = piece.name
    color = piece.color
    if invert_colors: # из-за различий темной и светлой темы, символы белых фигур кажутся черными, а черные белыми
        color = 'black' if color == 'white' else 'white'
    return SYMBOLS[piece_name][f'{color}_{view_mode}']
