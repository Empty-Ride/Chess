import pygame
import os
import sys
from piece import *

# Dynamic path resolution for PyInstaller
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

IMAGE_DIR = os.path.join(BASE_DIR, "assets")

class Graphics:
    def __init__(self,screen_size, square_size, offset = 2,background_color = (255, 250, 250)):
        self.image_cache = {}
        self.square_size = square_size
        self.screen = pygame.display.set_mode(screen_size)
        self.offset = offset
        self.load_all_assets()
        pygame.font.init()
        self.font = pygame.font.Font(None, 36)
        self.start_point = (int(screen_size[0]-self.square_size*8)/2, int(screen_size[1]+self.square_size*8)/2)
        self.promotion_rects = []
        pygame.init()
        self.screen.fill(background_color)


    def load_all_assets(self):
        if not os.path.exists(IMAGE_DIR):
            print("No Path Found")
            return
    
        for filename in os.listdir(IMAGE_DIR):
            if filename.endswith(".png"):
                key = filename.split('_png')[0]
                try:
                    img = pygame.image.load(os.path.join(IMAGE_DIR, filename)).convert_alpha()
                    scaled_img = pygame.transform.scale(img, (self.square_size, self.square_size))
                    self.image_cache[key] = scaled_img
                except pygame.error as e:
                    print("Error loading image:", e)

    def alert(self,alert_text):
        alert_surf = pygame.Surface((300, 20))
        alert_surf.set_alpha(240)
        alert_surf.fill((200, 0, 200))
        self.screen.blit(alert_surf, (0, 0))
    
        text_surf = self.font.render(alert_text, True, (0, 0, 0))
        self.screen.blit(text_surf, (0, 0))
        pygame.display.flip()

    def draw_board(self):
        for row in range(8):
            for col in range(8):
                x = self.start_point[0] + col*self.square_size
                y = self.start_point[1] - (row+1) * self.square_size
                if (row+col)%2 == 0:
                    self.screen.blit(self.image_cache['s_gray_dark'], (x, y))
                else:
                    self.screen.blit(self.image_cache['s_gray_light'], (x, y))
    
    def draw_pieces(self,state):
        for row in range(8):
            for col in range(8):
                x = self.start_point[0] + col * self.square_size + self.offset
                y = self.start_point[1] - (row+1) * self.square_size + self.offset
                piece = state[row][col]
                if piece is None:
                    continue
                if piece.color == Color.WHITE:
                    prefix = 'w_'
                else:
                    prefix = 'b_'
                suffix = type(piece).__name__.lower()
                self.screen.blit(self.image_cache[prefix + suffix], (x, y))
    
    def clicked_square(self,position):
        index = (int((self.start_point[1] - position[1]) / self.square_size), int((position[0] - self.start_point[0]) / self.square_size))
        if 0<=index[0]<8 and 0<=index[1]<8:
            return index
        else:
            return None
    
    def glow_legal_moves(self,legal_move_classes):
        for legal_move_class in legal_move_classes:
            legal_move = legal_move_class.next_position
            x = self.start_point[0] + (legal_move[1])*self.square_size
            y = self.start_point[1] - (legal_move[0]+1) * self.square_size
            glow_surf = pygame.Surface((self.square_size, self.square_size))

            glow_surf.fill((0, 0, 255))
            glow_surf.set_alpha(100)
            self.screen.blit(glow_surf, (x, y))

    def draw_promotion(self, promotion_square ):
        self.promotion_rects.clear()

        if promotion_square[0] == 7:
            q = (pygame.transform.scale(self.image_cache['w_queen'], (self.square_size/2, self.square_size/2)),Queen(Color.WHITE))
            n = (pygame.transform.scale(self.image_cache['w_knight'], (self.square_size/2, self.square_size/2)),Knight(Color.WHITE))
            b = (pygame.transform.scale(self.image_cache['w_bishop'], (self.square_size/2, self.square_size/2)),Bishop(Color.WHITE))
            r = (pygame.transform.scale(self.image_cache['w_rook'], (self.square_size/2, self.square_size/2)),Rook(Color.WHITE))
        elif promotion_square[0] == 0:
            q = (pygame.transform.scale(self.image_cache['b_queen'], (self.square_size/2, self.square_size/2)),Queen(Color.BLACK))
            n = (pygame.transform.scale(self.image_cache['b_knight'], (self.square_size/2, self.square_size/2)),Knight(Color.BLACK))
            b = (pygame.transform.scale(self.image_cache['b_bishop'], (self.square_size/2, self.square_size/2)),Bishop(Color.BLACK))
            r = (pygame.transform.scale(self.image_cache['b_rook'], (self.square_size/2, self.square_size/2)),Rook(Color.BLACK))
        j = 0
        x = self.start_point[0]+self.square_size*promotion_square[1]-self.square_size/2
        y = self.start_point[1]-self.square_size*promotion_square[0]
        for i in [q,r,n,b]:
            rect = pygame.Rect(x+self.square_size/2*j,y,self.square_size/2,self.square_size/2)
            self.promotion_rects.append((rect, i[1]))
            self.screen.blit(i[0], rect)
            j += 1




