from board import Board
from typing import Literal

class Game:
    def __init__(self):
        self.board = Board()
        self.turn: Literal['white', 'black'] = 'white'
        self.king_position: dict = {'white': (4, 7), 'black': (4, 0)}

    def legal_moves(self, x1, y1):
        piece = self.board.get_piece(x1, y1)
        if piece is None:
            raise ValueError('No piece to move')
        if piece.color != self.turn:
            raise ValueError('It\'s not your turn')
        
        moves = [(dx, dy) for dx, dy in piece.get_pseudo_moves(self.board) if not self.would_be_in_check_after_move(x1, y1, dx, dy)]
        
        if piece.name == 'King' and not piece.has_moved and not self.is_in_check(piece.color):
            y = piece.y

            # short
            rook = self.board.get_piece(7, y)
            if (
                rook is not None
                and rook.name == 'Rook'
                and rook.color == piece.color
                and not rook.has_moved
                and self.board.is_empty(5, y)
                and self.board.is_empty(6, y)
                and not self.would_be_in_check_after_move(4, y, 5, y)
                and not self.would_be_in_check_after_move(4, y, 6, y)
            ):
                moves.append((6, y))

            # long
            rook = self.board.get_piece(0, y)
            if (
                rook is not None
                and rook.name == 'Rook'
                and rook.color == piece.color
                and not rook.has_moved
                and self.board.is_empty(1, y)
                and self.board.is_empty(2, y)
                and self.board.is_empty(3, y)
                and not self.would_be_in_check_after_move(4, y, 3, y)
                and not self.would_be_in_check_after_move(4, y, 2, y)
            ):
                moves.append((2, y))
        # TODO: en passant
        return moves
    
    def all_legal_moves(self, color = None):
        if color is None:
            color = self.turn
        moves = []
        for piece in self.board.get_all_pieces(color=color):
            moves.extend(self.legal_moves(piece.x, piece.y))
        return moves
        
        
    def move(self, x1, y1, x2, y2):
        piece = self.board.get_piece(x1, y1)
        
        if piece is None:
            raise ValueError('No piece to move')
        if piece.color != self.turn:
            raise ValueError("It's not your turn ot it's not your color")
        if (x2, y2) not in self.legal_moves(x1, y1):
            raise ValueError('Illegal move for this piece')
    
        # рокировка
        if piece.name == 'King' and abs(x2 - x1) == 2:
            if x2 > x1:
                self.board.move_piece(7, y1, 5, y1)
            else:
                self.board.move_piece(0, y1, 3, y1)

        captured_piece = self.board.move_piece(x1, y1, x2, y2)
        # piece.has_moved = True # итак есть в move_piece
        if piece.name == 'King':
            self.king_position[piece.color] = (x2, y2)
        self.change_turn()
        return captured_piece

    def is_in_check(self, color=None): # цвет игрока, для которого проверяем шах
        if color is None:
            color = self.turn
        enemy_color = 'black' if color == 'white' else 'white'
        enemy_moves = self.board.get_all_pseudo_moves(enemy_color, attacks_only=True, include_start_square=False)
        king_position = self.king_position[color] 
        return king_position in enemy_moves

    def would_be_in_check_after_move(self, x1, y1, x2, y2):
        piece = self.board.get_piece(x1, y1)
        if piece is None:
            raise ValueError('No piece to move')
        captured_piece = self.board.get_piece(x2, y2)
        old_king_position = self.king_position[piece.color]

        self.board.set_piece(x1, y1, None)
        self.board.set_piece(x2, y2, piece)

        if piece.name == 'King':
            self.king_position[piece.color] = (x2, y2)
        in_check = self.is_in_check(piece.color)

        self.board.set_piece(x2, y2, captured_piece)
        self.board.set_piece(x1, y1, piece)
        self.king_position[piece.color] = old_king_position
        
        return in_check

    def square_from_notation(self, s: str) -> list:
        if len(s) != 2:
            raise ValueError('Notation is not correct')
        
        x, y = ord(s[0])-ord('a'), 8-int(s[1])
        
        if not (0 <= x <= 7 and 0 <= y <= 7):
            raise ValueError('Notation is not correct')
        
        return x, y
    
    def move_in_notation(self, notation):
        if len(notation) != 4:
            raise ValueError('Notation is not correct')

        x1, y1 = self.square_from_notation(notation[:2])
        x2, y2 = self.square_from_notation(notation[2:])

        return self.move(x1, y1, x2, y2)
    
    def change_turn(self):
        self.turn = 'black' if self.turn == 'white' else 'white'

