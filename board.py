from piece import *
from move import Move
from constants import Color
from evaluation import *
from zobrist_hashing import Hashing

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
        self.king_pos = [(0,4),(7,4)]
        self._history = []
        self.score = evaluate(self._state.copy())
        self.history_snapshot = []
        self.fifty_move_counter = 0
        self.king_mid_end = 'KING_MID'
        self.capture_point_count = [0,0]
        self.hashing = Hashing()
        self.current_hash = self.hashing.create_hash(self._state, Color.WHITE)




    def __getitem__(self, index):
        return self._state[index]

    def get_board_state(self):
        return self._state

    def update_board(self, move: Move):

        self.history_snapshot.append({
            'score': self.score,
            'king_mid_end': self.king_mid_end,
            'fifty_move_counter': self.fifty_move_counter,
            'capture_point_count': list(self.capture_point_count),
            'hash': self.current_hash
        })
        move.moved_piece.has_moved = True
        next_pos_piece = move.moved_piece
        if move.is_promotion:
            self._state[move.next_position[0]][move.next_position[1]] = move.promotion_piece
            next_pos_piece = move.promotion_piece
            if move.moved_piece.color == Color.WHITE:
                self.score += move.promotion_piece.value-100
            else:
                self.score -= move.promotion_piece.value-100
        else:
            self._state[move.next_position[0]][move.next_position[1]] = move.moved_piece
        self._state[move.current_position[0]][move.current_position[1]] = None
        self._history.append(move)
        if move.is_enpassant:
            self._state[move.current_position[0]][move.next_position[1]] = None

        if isinstance(move.moved_piece, King):
            self.king_pos[move.moved_piece.color.value] = move.next_position
            if move.moved_piece.color == Color.WHITE:
                self.score += PST[self.king_mid_end][7-move.next_position[0]][
                                  move.next_position[1]] - \
                              PST[self.king_mid_end][
                                  7-move.current_position[0]][move.current_position[1]]
            else:
                self.score -= PST[self.king_mid_end][move.next_position[0]][
                              move.next_position[1]] - \
                          PST[self.king_mid_end][
                              move.current_position[0]][move.current_position[1]]

            if move.is_castle:
                row = move.next_position[0]
                if move.next_position[1] == 6:
                    self._state[row][5] = self._state[row][7]
                    self._state[row][7] = None
                else:
                    self._state[row][3] = self._state[row][0]
                    self._state[row][0] = None
                rook_index = self.hashing.piece_index['Rook'] + 6 * move.moved_piece.color.value

                if move.next_position[1] == 6:  # Kingside
                    self.current_hash ^= self.hashing.pieces[row * 8 + 7][rook_index]  # Remove from corner
                    self.current_hash ^= self.hashing.pieces[row * 8 + 5][rook_index]  # Place next to king
                else:  # Queenside
                    self.current_hash ^= self.hashing.pieces[row * 8 + 0][rook_index]  # Remove from corner
                    self.current_hash ^= self.hashing.pieces[row * 8 + 3][rook_index]

        else:
            if move.moved_piece.color == Color.WHITE:
                self.score += PST[f'{move.moved_piece.__class__.__name__}'][7-move.next_position[0]][
                                  move.next_position[1]] - \
                              PST[f'{move.moved_piece.__class__.__name__}'][
                                  7-move.current_position[0]][move.current_position[1]]
            else:
                self.score -= PST[f'{move.moved_piece.__class__.__name__}'][move.next_position[0]][
                                  move.next_position[1]] - \
                              PST[f'{move.moved_piece.__class__.__name__}'][move.current_position[0]][
                                  move.current_position[1]]

        if move.captured_piece:

            # determine captured square (en-passant captures the pawn on the mover's current row)
            captured_row = move.current_position[0] if move.is_enpassant else move.next_position[0]
            captured_col = move.next_position[1]

            # determine PST key for captured piece (kings use king table)
            piece_key = 'KING_MID' if isinstance(move.captured_piece, King) else f"{move.captured_piece.__class__.__name__}"

            # PST rows are oriented from Black's perspective; flip rows for White pieces
            pst_row = 7 - captured_row if move.captured_piece.color == Color.WHITE else captured_row

            # sanity check to help catch unexpected indices
            if not (0 <= pst_row < 8 and 0 <= captured_col < 8):
                raise IndexError(f"Captured square out of bounds: pst_row={pst_row}, col={captured_col}, move={move}")

            if move.moved_piece.color == Color.WHITE:
                self.capture_point_count[0] += int(move.captured_piece.value/100)
                self.score += move.captured_piece.value + PST[piece_key][pst_row][captured_col]
            else:
                self.capture_point_count[1] += int(move.captured_piece.value/100)
                self.score -= move.captured_piece.value + PST[piece_key][pst_row][captured_col]

            self.fifty_move_counter=0
            if self.capture_point_count[0] >= 26 and self.capture_point_count[1]>= 26:
                self.king_mid_end = 'KING_END'

        elif not isinstance(move.moved_piece, Pawn):
            self.fifty_move_counter += 1
        else:
            self.fifty_move_counter = 0

        piece_index_curr = self.hashing.piece_index[f'{move.moved_piece.__class__.__name__}'] + 6 * move.moved_piece.color.value
        piece_index_next = self.hashing.piece_index[f'{next_pos_piece.__class__.__name__}'] + 6 * next_pos_piece.color.value

        if move.captured_piece is not None:
            captured_piece_index = self.hashing.piece_index[
                                       f'{move.captured_piece.__class__.__name__}'] + 6 * move.captured_piece.color.value
            cap_row = move.current_position[0] if move.is_enpassant else move.next_position[0]
            cap_col = move.next_position[1]

            self.current_hash ^= self.hashing.pieces[cap_row * 8 + cap_col][captured_piece_index]
        self.current_hash ^= self.hashing.pieces[move.current_position[0] * 8 + move.current_position[1]][piece_index_curr]
        self.current_hash ^= self.hashing.pieces[move.next_position[0] * 8 + move.next_position[1]][piece_index_next]
        self.current_hash ^= self.hashing.white_turn





    def undo_update(self, last_move: Move):
        self.current_hash = self.history_snapshot[-1]['hash']
        self.score = self.history_snapshot[-1]['score']
        self.capture_point_count = self.history_snapshot[-1]['capture_point_count']
        if last_move.is_enpassant:
            self._state[last_move.current_position[0]][last_move.next_position[1]] = last_move.captured_piece
            self._state[last_move.next_position[0]][last_move.next_position[1]] = None
        else:
            self._state[last_move.next_position[0]][last_move.next_position[1]] = last_move.captured_piece
        self._state[last_move.current_position[0]][last_move.current_position[1]] = last_move.moved_piece
        self._history.pop()

        last_move.moved_piece.has_moved = last_move.piece_had_moved

        if isinstance(last_move.moved_piece, King):
            self.king_pos[last_move.moved_piece.color.value] = last_move.current_position
        if last_move.is_castle:
            row = last_move.next_position[0]
            if last_move.next_position[1] == 6:
                self._state[row][7] = self._state[row][5]
                self._state[row][5] = None
            else:
                self._state[row][0] = self._state[row][3]
                self._state[row][3] = None
        self.king_mid_end = self.history_snapshot[-1]['king_mid_end']
        self.fifty_move_counter = self.history_snapshot[-1]['fifty_move_counter']
        self.history_snapshot.pop()

    def get_last_move(self):
        if self._history:
            return self._history[-1]
        return None


    def get_score(self):
        return self.score
