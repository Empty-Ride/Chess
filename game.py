from board import Board
from gamelogic import *

from constants import Color
import pygame
from graphics import Graphics
from engine import Engine
class Game:
    def __init__(self):
        self.board = Board()
        self.turn = Color.WHITE
        self.graphics = Graphics((640,640),75)
        self.to_glow_moves = []
        self.game_state = "NORMAL"
        self.last_move = None
        self.engine = Engine()


    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                if self.game_state == "NORMAL":
                    selected_index = self.graphics.clicked_square(pos)
                    if not self.to_glow_moves and selected_index:
                        self.to_glow_moves = get_legal_moves(self.board, selected_index, self.turn)
                    elif selected_index and selected_index == self.to_glow_moves[0].current_position:
                        self.to_glow_moves = []
                    else:
                        for move in self.to_glow_moves:
                            if move.next_position == selected_index:
                                if move.is_promotion:
                                    self.game_state = "PROMOTION"
                                    self.last_move = move
                                    break
                                self.board.update_board(move)
                                self.last_move = move
                                self.to_glow_moves = []
                                if self.turn == Color.WHITE:
                                    self.turn = Color.BLACK
                                else:
                                    self.turn = Color.WHITE
                elif self.game_state == "PROMOTION":
                    for rect in self.graphics.promotion_rects:
                        if rect[0].collidepoint(pos):
                            self.last_move.promotion_piece = rect[1]
                            self.board.update_board(self.last_move)

                            self.game_state = "NORMAL"
                            self.to_glow_moves = []
                            if self.turn == Color.WHITE:
                                self.turn = Color.BLACK
                            else:
                                self.turn = Color.WHITE
                            break
        return True



    def run(self):
        running = True
        state = self.board.get_board_state()
        while running:
            self.graphics.draw_board()
            if not self.handle_events():
                running = False
            if self.turn == Color.BLACK:
                move = self.engine.get_best_move(self.board)
                if move:
                    self.board.update_board(move)
                    self.turn = Color.WHITE
                else:
                    pass

            if self.game_state == "NORMAL":

                if self.board.fifty_move_counter == 100:
                    self.graphics.alert("Draw")
                    pygame.time.delay(2000)
                    running = False


                self.graphics.glow_legal_moves(self.to_glow_moves)
            if self.game_state == "PROMOTION":
                self.graphics.draw_promotion(self.last_move.next_position)

            self.graphics.draw_pieces(state)
            if not has_any_legal_move(self.board, self.turn):
                if self.turn == Color.WHITE and check_check(self.board.king_pos[0], self.board, self.turn):
                    self.graphics.alert("Black Wins")
                elif self.turn == Color.BLACK and check_check(self.board.king_pos[1], self.board, self.turn):
                    self.graphics.alert("White Wins")
                else:
                    self.graphics.alert("Draw")
                pygame.time.delay(2000)
                running = False
            pygame.display.flip()




