import time
from gamelogic import *
from transposition_table import Table


class Engine:
    def __init__(self, time_limit= 10, color=Color.BLACK, max_depth=4):
        self.time_limit = time_limit
        self.color = color
        self.start_time = 0
        self.max_depth = max_depth
        self.tt = Table()

    def negamax(self, board, depth, max_depth, current_player, alpha=-19000, beta=19000):
        # Abort deep searches instantly if time is up
        if time.perf_counter() - self.start_time >= self.time_limit:
            return 0

        check_table = self.tt.table.get(board.current_hash, None)
        if check_table is not None and check_table['depth'] >= max_depth - depth:
            if check_table['flag'] == 'exact':
                return check_table['score']
            if check_table['flag'] == 'beta':
                if check_table['score'] >= beta:
                    return check_table['score']
            if check_table['flag'] == 'alpha':
                if check_table['score'] <= alpha:
                    return check_table['score']

        if not has_any_legal_move(board, current_player):
            if check_check(board.king_pos[current_player.value], board, current_player):
                return -20000
            else:
                return 0

        if depth == max_depth:
            score = board.get_score()
            return score if current_player == Color.WHITE else -score

        next_player = Color.WHITE if current_player == Color.BLACK else Color.BLACK
        best_score = -19000
        all_moves = get_all_moves(board, current_player)

        # FIX: Safe dictionary get to avoid KeyError
        tt_data = self.tt.table.get(board.current_hash, None)
        flag = 'alpha'
        best_move = all_moves[0] if all_moves else None

        if tt_data is not None and tt_data['best_move'] is not None:
            tt_move = tt_data['best_move']
            for i in range(len(all_moves)):
                if all_moves[i] == tt_move:
                    all_moves[0], all_moves[i] = all_moves[i], all_moves[0]
                    break

        for move in all_moves:
            board.update_board(move)
            score = -self.negamax(board, depth + 1, max_depth, next_player, -beta, -alpha)
            board.undo_update(move)

            if score > best_score:
                best_score = score
                best_move = move

            if alpha < score:
                flag = 'exact'
                alpha = score

            if alpha >= beta:
                flag = 'beta'
                break

        self.tt.update_table(board.current_hash, best_score, max_depth - depth, flag, best_move)
        return best_score

    def get_best_move(self, board):
        self.start_time = time.perf_counter()
        next_player = Color.WHITE if self.color == Color.BLACK else Color.BLACK

        all_moves = get_all_moves(board, self.color)
        best_move = all_moves[0] if all_moves else None
        prev_best_move = best_move

        for iterative_depth in range(1, self.max_depth + 1):
            alpha = -19000
            beta = 19000
            best_score = -19000

            # FIX: Moved TT lookup INSIDE the loop so it sorts root moves
            # based on the best move found in the previous depth
            tt_data = self.tt.table.get(board.current_hash, None)
            if tt_data is not None and tt_data['best_move'] is not None:
                tt_move = tt_data['best_move']
                for i in range(len(all_moves)):
                    if all_moves[i] == tt_move:
                        all_moves[0], all_moves[i] = all_moves[i], all_moves[0]
                        break

            for move in all_moves:
                board.update_board(move)
                score = -self.negamax(board, 1, iterative_depth, next_player, -beta, -alpha)
                board.undo_update(move)

                # If time ran out during the negamax call, immediately return previous depth's best
                if time.perf_counter() - self.start_time >= self.time_limit:
                    return prev_best_move

                if score > best_score:
                    best_score = score
                    best_move = move

                alpha = max(alpha, best_score)

            prev_best_move = best_move

        return best_move

