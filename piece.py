from constants import Color


class Piece:
    DIRECTIONS = []
    def __init__(self,color):
        self.color = color
        self.has_moved = False
        self.value = 0

    def get_moves(self, position, board):
        possible_moves = []
        for direction in self.DIRECTIONS:
            x = position[0]+direction[0]
            y = position[1]+direction[1]
            while 0<=x<8 and 0<=y<8:
                if board[x][y] is None:
                    possible_moves.append((x,y))
                elif board[x][y].color == self.color:
                    break
                else:
                    possible_moves.append((x,y))
                    break
                x = x+direction[0]
                y = y+direction[1]

        return possible_moves


class Pawn(Piece):
    def __init__(self,color):
        super().__init__(color)
        self.value = 100

    def get_moves(self, position, board):
        possible_moves = []
        x = position[0]
        y = position[1]
        if self.color == Color.WHITE:
            if 0<=x+1<8 and board[x+1][y] is None:
                possible_moves.append((x+1,y))
                if x == 1:
                    if board[x+2][y] is None:
                        possible_moves.append((x+2,y))
            for i in [-1,1]:
                if 0<=y+i<8:
                    if board[x+1][y+i] is not None and board[x+1][y+i].color == Color.BLACK:
                        possible_moves.append((x+1,y+i))
            return possible_moves
        else:
            if 0<=x-1<8 and board[x-1][y] is None:
                possible_moves.append((x-1,y))
                if x == 6:
                    if board[x-2][y] is None:
                        possible_moves.append((x-2,y))
            for i in [-1,1]:
                if 0<=y+i<8:
                    if board[x-1][y+i] is not None and board[x-1][y+i].color == Color.WHITE:
                        possible_moves.append((x-1,y+i))
            return possible_moves


class Rook(Piece):
    DIRECTIONS = [(1,0),(-1,0),(0,1),(0,-1)]
    def __init__(self,color):
        super().__init__(color)
        self.value = 500



class Bishop(Piece):
    DIRECTIONS = [(1,1),(-1,-1),(1,-1),(-1,1)]
    def __init__(self,color):
        super().__init__(color)
        self.value = 330


class Knight(Piece):
    OFFSETS = [(2,1),(2,-1),(-2,1),(-2,-1),(-1,2),(-1,-2),(1,2),(1,-2)]
    def __init__(self,color):
        super().__init__(color)
        self.value = 320

    def get_moves(self, position, board):
        x = position[0]
        y = position[1]
        possible_moves = []
        for offset in self.OFFSETS:
            if 0<=x+offset[0]<8 and 0<=y+offset[1]<8:
                if board[x+offset[0]][y+offset[1]] is None or board[x+offset[0]][y+offset[1]].color != self.color:
                   possible_moves.append((x+offset[0],y+offset[1]))

        return possible_moves


class Queen(Piece):
    DIRECTIONS = [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,-1),(-1,1)]
    def __init__(self,color):
        super().__init__(color)
        self.value = 900


class King(Piece):
    STEPS = [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,-1),(-1,1)]
    def __init__(self, color):
        super().__init__(color)
        self.value = 20000

    def get_moves(self, position, board):
        x = position[0]
        y = position[1]
        possible_moves = []
        for step in self.STEPS:
            move = (x+step[0],y+step[1])
            if 0<=move[0]<8 and 0<=move[1]<8:
                if board[move[0]][move[1]] is None or board[move[0]][move[1]].color != self.color:
                    possible_moves.append(move)

        return possible_moves
