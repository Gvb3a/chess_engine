from piece import Piece, King, Queen, Rook, Bishop, Knight, Pawn, get_piece_view
from typing import Literal

class Board:
    def __init__(self, setup=True):
        self.grid = [[None for _ in range (8)] for _ in range(8)]
        if setup:
            self.setup_start_position()
        self.render_options = {
            'view_mode': 'symbol',
            'white_perspective': True,
            'coordinates_on_all_sides': False,
            'border_style': 0,  # 0 - без рамки
            'empty_square': '·',
            'cell_gap': ' ',
            'cell_gap_size': 1,
        }
    def is_inside(self, x, y) -> bool:
        return 0 <= x <= 7 and 0 <= y <= 7

    def get_piece(self, x, y) -> Piece:
        if not self.is_inside(x, y):
            raise ValueError('Position is outside the board')
        return self.grid[y][x]

    def set_piece(self, x, y, piece) -> None:
        if not self.is_inside(x, y):
            raise ValueError("Position is outside the board")

        self.grid[y][x] = piece

        if piece is not None: # можем передовать None чтобы очищать клетку
            piece.x = x
            piece.y = y

    def is_empty(self, x, y) -> bool:
        return self.get_piece(x, y) is None

    def is_own_piece(self, x, y, color) -> bool:
        piece = self.get_piece(x, y)
        if piece is None:
            return False

        return piece.color == color

    def is_enemy_piece(self, x, y, color) -> bool:
        piece = self.get_piece(x, y)
        if piece is None:
            return False

        return piece.color != color

    def remove(self, x, y) -> Piece:
        if not self.is_inside(x, y):
            raise ValueError('Position is outside the board')

        piece = self.grid[y][x] # неплохо возращать фигуру которую мы снимаем
        self.grid[y][x] = None

        return piece

    def move_piece(self, x1, y1, x2, y2) -> Piece:

        # захотелось ошибок добавить, может помогут 
        if not self.is_inside(x1, y1):
            raise ValueError('Start position is outside the board')

        if not self.is_inside(x2, y2):
            raise ValueError('End position is outside the board')

        piece = self.get_piece(x1, y1)
        if piece is None:
            raise ValueError('No piece to move')

        if self.is_own_piece(x2, y2, piece.color):
            raise ValueError('Cannot capture your own piece')

        captured_piece = self.get_piece(x2, y2)
        self.set_piece(x1, y1, None)
        self.set_piece(x2, y2, piece)
        piece.has_moved = True
        return captured_piece




    def setup_start_position(self) -> None:
        pieces = [Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook]
        for x, piece_class in enumerate(pieces):
            self.set_piece(x, 0, piece_class('black', x, 0))
            self.set_piece(x, 7, piece_class('white', x, 7))

            self.set_piece(x, 1, Pawn('black', x, 1))
            self.set_piece(x, 6, Pawn('white', x, 6))




    def get_all_pieces(self, color=None) -> list[Piece]:
        pieces = []
        for x in range(8):
            for y in range(8):
                piece = self.get_piece(x, y)
                if piece is not None and (color is None or piece.color == color):
                    pieces.append(piece)
        return pieces

    def find_king(self, color) -> tuple:  # лучше просто хранить координаты королей
        for piece in self.get_all_pieces(color):
            if piece.name == 'King':
                return self.x, self.y
        raise ValueError('King not found')

    def get_all_pseudo_moves(self, color, attacks_only = False, include_start_square: bool = True) -> list[tuple]:
        moves = []
        for piece in self.get_all_pieces(color):
            for x, y in piece.get_pseudo_moves(self, attacks_only = attacks_only):
                if include_start_square:
                    moves.append((piece.x, piece.y, x, y))
                else:
                    moves.append((x, y))
        return moves


    def __str__(self):
        return self.render()

    
    def render(self, **options) -> str:
        config = self.render_options.copy()
        config.update(options)
        view_mode = config['view_mode']
        white_perspective = config['white_perspective']
        coordinates_on_all_sides = config['coordinates_on_all_sides']
        border_style = config['border_style']
        empty_square = config['empty_square']
        cell_gap = config['cell_gap']
        cell_gap_size = config['cell_gap_size']
        
        BORDER_STYLES = {
            0: {'name': 'none', 'top_left': '', 'top_right': '', 'bottom_left': '', 'bottom_right': '', 'horizontal': '', 'vertical': ''},
            1: {'name': 'light', 'top_left': '┌', 'top_right': '┐', 'bottom_left': '└', 'bottom_right': '┘', 'horizontal': '─', 'vertical': '│'},
            2: {'name': 'rounded', 'top_left': '╭', 'top_right': '╮', 'bottom_left': '╰', 'bottom_right': '╯', 'horizontal': '─', 'vertical': '│'},
            3: {'name': 'double', 'top_left': '╔', 'top_right': '╗', 'bottom_left': '╚', 'bottom_right': '╝', 'horizontal': '═', 'vertical': '║'},
            4: {'name': 'heavy', 'top_left': '┏', 'top_right': '┓', 'bottom_left': '┗', 'bottom_right': '┛', 'horizontal': '━', 'vertical': '┃'},
        }
        style = BORDER_STYLES[border_style]
        result = ''
        if coordinates_on_all_sides:
            result +=  ' ' * (2 if border_style == 0 else 4) + f"{' '*cell_gap_size}".join(list('abcdefgh' if white_perspective else 'hgfedcba')) + '\n'


        if border_style != 0:
            result +=  ' ' * (3 if border_style == 0 else 2) + style['top_left'] + style['horizontal']*(10+7*cell_gap_size) + style['top_right']+ '\n'

        y_range = range(8) if white_perspective else range(7, -1, -1)
        x_range = range(8) if white_perspective else range(7, -1, -1)
        for y in y_range:
            result += str(str(8-y) if white_perspective else str(y+1)) + str(f" {style['vertical']} " if border_style else ' ')
            result += str(cell_gap*cell_gap_size).join([get_piece_view(self.get_piece(x, y), view_mode, empty_square) for x in x_range])
            if coordinates_on_all_sides:
                result +=  str(f" {style['vertical']} " if border_style else ' ') + str(str(8-y) if white_perspective else str(y+1)) + '\n'
            else:
                result += f" {style['vertical']}\n"

        if border_style != 0:
           result +=  ' ' * (3 if border_style == 0 else 2) + style['bottom_left'] + style['horizontal']*(10+7*cell_gap_size) + style['bottom_right']+ '\n'
        
        result +=  ' ' * (2 if border_style == 0 else 4) + f"{' '*cell_gap_size}".join(list('abcdefgh' if white_perspective else 'hgfedcba')) + '\n'


        return result

