import random
from constants import Color
from gamelogic import can_castle
class Hashing:
    def __init__(self):
        random.seed(1)
        self.pieces = [[random.getrandbits(64) for _ in range(12)] for _ in range(64)]
        self.white_turn = random.getrandbits(64)
        self.castle_check = [random.getrandbits(64) for _ in range(16)]
        self.piece_index = {
            'King':0,
            'Queen':1,
            'Rook':2,
            'Bishop':3,
            'Knight':4,
            'Pawn':5,
        }

    def create_hash(self,board,turn):
        # white king,queen,rook,bishop,knight,pawn 0-5
        # black white king,queen,rook,bishop,knight,pawn 6-11
        hash_value = 0
        for x in range(8):
            for y in range(8):
                piece = board[x][y]
                if piece is not None:
                    piece_index = self.piece_index[f'{piece.__class__.__name__}']+6*piece.color.value
                    hash_value ^= self.pieces[x * 8 + y][piece_index]

        castle_index = 0
        if can_castle(board, Color.WHITE, 'king'):  castle_index |= 1  # bit 0
        if can_castle(board, Color.WHITE, 'queen'): castle_index |= 2  # bit 1
        if can_castle(board, Color.BLACK, 'king'):  castle_index |= 4  # bit 2
        if can_castle(board, Color.BLACK, 'queen'): castle_index |= 8  # bit 3

        hash_value ^= self.castle_check[castle_index]

        if turn == Color.WHITE:
            hash_value ^= self.white_turn

        return hash_value


