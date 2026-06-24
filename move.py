class Move:

    def __init__(self, current_position, next_position, board,is_castle = False, is_promotion = False, is_enpassant = False):
        self.current_position = current_position
        self.next_position = next_position
        self.moved_piece = board[self.current_position[0]][self.current_position[1]]
        if is_enpassant:
            self.captured_piece = board[self.current_position[0]][self.next_position[1]]
        else:
            self.captured_piece = board[self.next_position[0]][self.next_position[1]]
        self.piece_had_moved = self.moved_piece.has_moved

        self.is_castle = is_castle
        self.is_enpassant = is_enpassant
        self.is_promotion = is_promotion
        self.promotion_piece = None
