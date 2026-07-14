from move import Move
from piece import *
from constants import Color
from copy import copy

def check_check(position,board,turn):
    king_position = position
    knight_offsets = [(2,1),(2,-1),(-2,1),(-2,-1),(-1,2),(-1,-2),(1,2),(1,-2)]
    king_offsets = [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,-1),(-1,1)]
    rook_directions = [(1,0),(-1,0),(0,1),(0,-1)]
    bishop_directions = [(1,1),(-1,1),(1,-1),(-1,-1)]
    def check_offsets(offsets, piece_type):
        for offset in offsets:
            x = king_position[0]+ offset[0]
            y = king_position[1] + offset[1]
            if 0 <= x < 8 and 0 <= y < 8:
                item = board[x][y]
                if item is not None and item.color != turn and isinstance(item, piece_type):
                    return True

        return False

    def check_in_direction(directions,piece_type):
        for direction in directions:
            x = king_position[0] + direction[0]
            y = king_position[1] + direction[1]
            while 0 <= x < 8 and 0 <= y < 8:
                item = board[x][y]
                if item is None:
                    pass
                elif (isinstance(item,piece_type) or isinstance(item,Queen)) and item.color != turn:
                    return True
                elif isinstance(item,Piece):
                    break
                x = x + direction[0]
                y = y + direction[1]

        return False

    if check_in_direction(rook_directions,Rook) or check_in_direction(bishop_directions,Bishop):
        return True

    if check_offsets(knight_offsets,Knight) or check_offsets(king_offsets,King):
        return True

    if turn == Color.WHITE:
        x = king_position[0] + 1
        for dy in [-1, 1]:
            y = king_position[1] + dy
            if 0 <= x < 8 and 0 <= y < 8:
                item = board[x][y]
                if item is not None and item.color == Color.BLACK and isinstance(item, Pawn):

                    return True

    elif turn == Color.BLACK:
        x = king_position[0] - 1
        for dy in [-1, 1]:
            y = king_position[1] + dy
            if 0 <= x < 8 and 0 <= y < 8:
                item = board[x][y]
                if item is not None and item.color == Color.WHITE and isinstance(item, Pawn):

                    return True

    return False


def get_legal_moves(board,position:tuple[int,int],turn):
    legal_moves = []
    selected_piece = board[position[0]][position[1]]

    if selected_piece is not None and  turn == selected_piece.color:
        pseudo_legal_moves = selected_piece.get_moves(position,board)
        last_move = board.get_last_move()
        if isinstance(selected_piece, Pawn):
            if  last_move and isinstance(last_move.moved_piece, Pawn):
                if last_move.next_position[0] == position[0] and (
                        abs(last_move.next_position[0] - last_move.current_position[0]) == 2) and (
                        last_move.next_position[1] - 1 == position[1] or last_move.next_position[1] + 1 == position[1]):
                    if turn == Color.WHITE:
                        enpassant_move = Move(position, (5, last_move.current_position[1]), board.get_board_state(), is_enpassant=True)
                    else:
                        enpassant_move = Move(position, (2, last_move.current_position[1]), board.get_board_state(), is_enpassant=True)
                    pseudo_legal_moves.append(enpassant_move)
        for target_index in pseudo_legal_moves:
            if isinstance(target_index, Move):
                move = target_index
            else:
                move = Move(position,target_index, board.get_board_state())
            board.update_board(move)
            if turn == Color.BLACK and not check_check(board.king_pos[1],board,turn):
                legal_moves.append(move)
            elif turn == Color.WHITE and not check_check(board.king_pos[0],board,turn):
                legal_moves.append(move)

            board.undo_update(move)

        if isinstance(selected_piece, King):
            row = position[0]
            if can_castle(board, turn, 'king'):
                castle_move = Move(position, (row, 6), board.get_board_state(), is_castle=True)
                legal_moves.append(castle_move)

            if can_castle(board, turn, 'queen'):
                castle_move = Move(position, (row, 2), board.get_board_state(), is_castle=True)
                legal_moves.append(castle_move)

    if isinstance(selected_piece, Pawn):
        # Expand pawn moves that reach the final rank into promotion options
        expanded_moves = []
        for move in legal_moves:
            # Promotion conditions: black promotes on row 0, white on row 7
            if (selected_piece.color == Color.BLACK and move.next_position[0] == 0) or (
                    selected_piece.color == Color.WHITE and move.next_position[0] == 7):
                move.is_promotion = True
                # Replace the single move with all promotion piece choices (include Queen)
                promotion_pieces = [Queen(selected_piece.color), Knight(selected_piece.color), Rook(selected_piece.color), Bishop(selected_piece.color)]
                for piece in promotion_pieces:
                    dummy_move = copy(move)
                    dummy_move.promotion_piece = piece
                    expanded_moves.append(dummy_move)
            else:
                expanded_moves.append(move)
        # replace legal_moves with expanded list
        legal_moves = expanded_moves


    return legal_moves

def has_any_legal_move(board,turn):
    for x in range(8):
        for y in range(8):
            piece = board[x][y]
            if piece is not None and piece.color == turn:
                if get_legal_moves(board,(x, y),turn):
                    return True
    return False


def check_promotion(move:Move):
    if isinstance(move.moved_piece, Pawn):
        if (move.moved_piece.color == Color.WHITE and move.next_position[0] == 7) or (move.moved_piece.color == Color.BLACK and move.next_position[0] == 0):
            return True
    return False


def can_castle(board, turn, side):

    row = 7 if turn == Color.BLACK else 0

    # Define the differences using a data lookup map
    castle_data = {
        'king': {
            'rook_col': 7,
            'empty_cols': [5, 6],
            'safe_cols': [4, 5, 6]
        },
        'queen': {
            'rook_col': 0,
            'empty_cols': [1, 2, 3],
            'safe_cols': [4, 3, 2]
        }
    }

    data = castle_data[side]

    king = board[row][4]
    rook = board[row][data['rook_col']]

    if not isinstance(king, King) or not isinstance(rook, Rook):
        return False
    if king.has_moved or rook.has_moved:
        return False

    for col in data['empty_cols']:
        if board[row][col] is not None:
            return False

    for col in data['safe_cols']:
        if check_check((row, col), board, turn):
            return False

    return True

def score_move(move:Move):
    if move.captured_piece:
        return 1000 + move.captured_piece.value - move.moved_piece.value
    return 0

def get_all_moves(board,turn):
    all_moves = []
    for x in range(8):
        for y in range(8):
            piece = board[x][y]
            if piece is not None and piece.color == turn:
                moves = get_legal_moves(board, (x, y), turn)
                if moves:
                    all_moves.extend(moves)
    all_moves.sort(key=score_move, reverse=True)
    return all_moves
