from piece import *
from move import Move
from constants import Color

class Board:
    def __init__(self, state = None):
        if state is None:
            self._state = [
                [Rook(Color.WHITE),Knight(Color.WHITE),Bishop(Color.WHITE),Queen(Color.WHITE),King(Color.WHITE),Bishop(Color.WHITE),Knight(Color.WHITE),Rook(Color.WHITE)],
                [Pawn(Color.WHITE) for _ in range(8)],
                [None for _ in range(8)],
                [None for _ in range(8)],
                [None for _ in range(8)],
                [None for _ in range(8)],
                [Pawn(Color.BLACK) for _ in range(8)],
                [Rook(Color.BLACK),Knight(Color.BLACK),Bishop(Color.BLACK),Queen(Color.BLACK),King(Color.BLACK),Bishop(Color.BLACK),Knight(Color.BLACK),Rook(Color.BLACK)]
            ]
        else: self._state = state
        self.white_king_pos = (0,4)
        self.black_king_pos = (7,4)
        self.history = []

    def __getitem__(self, index):
        return self._state[index]

    def get_board_state(self):
        return self._state

    def update_board(self, move: Move):
        move.moved_piece.has_moved = True
        if move.is_promotion:
            self._state[move.next_position[0]][move.next_position[1]] = move.promotion_piece
        else:
            self._state[move.next_position[0]][move.next_position[1]] = move.moved_piece
        self._state[move.current_position[0]][move.current_position[1]] = None
        self.history.append(move)
        if move.is_enpassant:
            self._state[move.current_position[0]][move.next_position[1]] = None

        if isinstance(move.moved_piece, King):
            if move.moved_piece.color == Color.BLACK:
                self.black_king_pos = (move.next_position[0], move.next_position[1])
            else:
                self.white_king_pos = (move.next_position[0], move.next_position[1])
            if move.is_castle:
                row = move.next_position[0]
                if move.next_position[1] == 6:
                    self._state[row][5] = self._state[row][7]
                    self._state[row][7] = None
                else:
                    self._state[row][3] = self._state[row][0]
                    self._state[row][0] = None


    def undo_update(self, last_move: Move):
        if last_move.is_enpassant:
            self._state[last_move.current_position[0]][last_move.next_position[1]] = last_move.captured_piece
            self._state[last_move.next_position[0]][last_move.next_position[1]] = None
        else:
            self._state[last_move.next_position[0]][last_move.next_position[1]] = last_move.captured_piece
        self._state[last_move.current_position[0]][last_move.current_position[1]] = last_move.moved_piece
        self.history.pop()
        last_move.moved_piece.has_moved = last_move.piece_had_moved
        if isinstance(last_move.moved_piece, King):
            if last_move.moved_piece.color == Color.BLACK:
                self.black_king_pos = (last_move.current_position[0], last_move.current_position[1])
            else:
                self.white_king_pos = (last_move.current_position[0], last_move.current_position[1])
        if last_move.is_castle:
            row = last_move.next_position[0]
            if last_move.next_position[1] == 6:
                self._state[row][7] = self._state[row][5]
                self._state[row][5] = None
            else:
                self._state[row][0] = self._state[row][3]
                self._state[row][3] = None
        last_move.promotion_piece = None

    def get_last_move(self):
        if self.history:
            return self.history[-1]
        return None