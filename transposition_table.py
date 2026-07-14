class Table:
    def __init__(self):
        self.table = {}

    def __getitem__(self,board_hash):
        return self.table.get(board_hash, None)

    def update_table(self,board_hash,score,depth,flag= 'alpha',best_move = None):
        self.table[board_hash] = {
            'score': score,
            'depth': depth,
            'flag': flag,
            'best_move': best_move
        }
        return self.table[board_hash]