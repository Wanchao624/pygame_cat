import pygame
from settings import *
import ai 
import random

CAT_THINK_COOLDOWN = 300 

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.original_image = pygame.Surface((TILE_SIZE - 10, TILE_SIZE - 10)).convert_alpha()
        self.original_image.fill(WHITE)
        self.image = self.original_image.copy()
        
        self.rect = self.image.get_rect(topleft=(x, y))
        self.image_rect = self.rect.copy()
        
        self.speed_x = 0
        self.speed_y = 0

    def update(self, walls, is_buffed=False, is_power=False, is_ghost=False, is_clone_active=False):
        
        self.rect.x += self.speed_x
        hits = pygame.sprite.spritecollide(self, walls, False)
        for hit in hits:
            if self.speed_x > 0: self.rect.right = hit.rect.left
            if self.speed_x < 0: self.rect.left = hit.rect.right
        
        self.rect.y += self.speed_y
        hits = pygame.sprite.spritecollide(self, walls, False)
        for hit in hits:
            if self.speed_y > 0: self.rect.bottom = hit.rect.top
            if self.speed_y < 0: self.rect.top = hit.rect.bottom

        new_center = self.rect.center
        
        if is_power:
            new_size = (int(self.original_image.get_width() * 1.5), int(self.original_image.get_height() * 1.5))
            self.image = pygame.transform.scale(self.original_image, new_size)
            self.image.fill(PLAYER_COLOR_BUFF)
        elif is_buffed:
            self.image = self.original_image.copy()
            self.image.fill(PLAYER_COLOR_BUFF)
        else:
            self.image = self.original_image.copy()
            self.image.fill(WHITE)
            
        if is_ghost or is_clone_active:
            self.image.set_alpha(SEMI_TRANSPARENT_ALPHA)
        else:
            self.image.set_alpha(255)
        
        self.image_rect = self.image.get_rect(center=new_center)

class Cat(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((TILE_SIZE - 10, TILE_SIZE - 10))
        self.image.fill(RED)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.current_path = [] 
        self.last_think_time = 0 
        self.target_pixel_pos = None 
        self.ai_state = "WANDERING"
        self.current_speed = CAT_WANDERING_SPEED
        self.last_known_player_grid_pos = None 

    def _get_random_wander_target(self, grid_snapshot):
        height = len(grid_snapshot)
        width = len(grid_snapshot[0]) if height > 0 else 0
        for _ in range(50):
            x, y = random.randint(0, width - 1), random.randint(0, height - 1)
            if grid_snapshot[y][x] == 0:
                return (x, y)
        return None 

    def _decide_action(self, player_rect, grid_snapshot, current_buff="NONE", clone_pos=None):
        height = len(grid_snapshot)
        width = len(grid_snapshot[0]) if height > 0 else 0
        start_grid_pos = (self.rect.centerx // TILE_SIZE, self.rect.centery // TILE_SIZE)
        
        path = []

        if current_buff == "POWER":
            self.ai_state = "FLEEING"
            self.current_speed = CAT_FLEEING_SPEED
            
            player_grid_pos = (player_rect.centerx // TILE_SIZE, player_rect.centery // TILE_SIZE)
            player_pos_was_valid = False
            if 0 <= player_grid_pos[1] < height and 0 <= player_grid_pos[0] < width:
                if grid_snapshot[player_grid_pos[1]][player_grid_pos[0]] == 0:
                    grid_snapshot[player_grid_pos[1]][player_grid_pos[0]] = 1
                    player_pos_was_valid = True
            
            random_target = self._get_random_wander_target(grid_snapshot)
            
            if player_pos_was_valid:
                grid_snapshot[player_grid_pos[1]][player_grid_pos[0]] = 0

            if random_target:
                path = ai.find_path(grid_snapshot, start_grid_pos, random_target)
            
            self.current_path = path
            self.target_pixel_pos = None
            return
        
        end_grid_pos = None
        if clone_pos is not None:
            self.ai_state = "HUNTING"
            end_grid_pos = clone_pos 
            self.last_known_player_grid_pos = None
        elif current_buff == "INVISIBILITY":
            self.ai_state = "WANDERING"
            self.last_known_player_grid_pos = None
        else:
            end_grid_pos = (player_rect.centerx // TILE_SIZE, player_rect.centery // TILE_SIZE)
            is_target_valid = (0 <= end_grid_pos[1] < height and 
                               0 <= end_grid_pos[0] < width and 
                               grid_snapshot[end_grid_pos[1]][end_grid_pos[0]] == 0)
            
            if is_target_valid:
                self.ai_state = "HUNTING"
                self.last_known_player_grid_pos = end_grid_pos
            else:
                if self.last_known_player_grid_pos:
                    self.ai_state = "HUNTING"
                    end_grid_pos = self.last_known_player_grid_pos
                else:
                    self.ai_state = "WANDERING"

        if self.ai_state == "HUNTING":
            self.current_speed = CAT_HUNTING_SPEED
            if end_grid_pos:
                path = ai.find_path(grid_snapshot, start_grid_pos, end_grid_pos)
            if not path:
                self.ai_state = "WANDERING"
        
        if self.ai_state == "WANDERING":
            self.current_speed = CAT_WANDERING_SPEED
            random_target = self._get_random_wander_target(grid_snapshot)
            if random_target:
                path = ai.find_path(grid_snapshot, start_grid_pos, random_target)

        if current_buff == "GRAVITY":
            self.current_speed = max(0, self.current_speed + GRAVITY_DEBUFF)
            
        self.current_path = path
        self.target_pixel_pos = None 

    def _follow_path(self, walls):
        if not self.target_pixel_pos and self.current_path:
            next_grid_pos = self.current_path.pop(0) 
            self.target_pixel_pos = (next_grid_pos[0] * TILE_SIZE + TILE_SIZE // 2, next_grid_pos[1] * TILE_SIZE + TILE_SIZE // 2)
        if self.target_pixel_pos:
            dx = dy = 0
            if self.rect.centerx < self.target_pixel_pos[0]: dx = self.current_speed
            if self.rect.centerx > self.target_pixel_pos[0]: dx = -self.current_speed
            if self.rect.centery < self.target_pixel_pos[1]: dy = self.current_speed
            if self.rect.centery > self.target_pixel_pos[1]: dy = -self.current_speed
            self.rect.x += dx
            hits = pygame.sprite.spritecollide(self, walls, False)
            for hit in hits:
                if dx > 0: self.rect.right = hit.rect.left
                if dx < 0: self.rect.left = hit.rect.right
                self.current_path = []; self.target_pixel_pos = None; break 
            self.rect.y += dy
            hits = pygame.sprite.spritecollide(self, walls, False)
            for hit in hits:
                if dy > 0: self.rect.bottom = hit.rect.top
                if dy < 0: self.rect.top = hit.rect.bottom
                self.current_path = []; self.target_pixel_pos = None; break 
            if self.target_pixel_pos:
                target_rect = pygame.Rect(self.target_pixel_pos[0] - self.current_speed, self.target_pixel_pos[1] - self.current_speed, self.current_speed * 2, self.current_speed * 2)
                if self.rect.colliderect(target_rect):
                    self.target_pixel_pos = None 

    def update(self, player_rect, walls, grid_snapshot, current_buff="NONE", buff_timer=0, clone_pos=None):
        
        if current_buff == "FREEZE":
            self.image.fill(LIGHT_BLUE_FREEZE)
            self.current_path = []
            self.target_pixel_pos = None
            return
        else:
            self.image.fill(RED)
        
        now = pygame.time.get_ticks()
        
        think_now = False
        
        if current_buff == "POWER":
            self.ai_state = "FLEEING"
            if not self.current_path and not self.target_pixel_pos:
                think_now = True
        else:
            if (now - self.last_think_time > CAT_THINK_COOLDOWN) or \
               (not self.current_path and not self.target_pixel_pos):
                think_now = True
        
        if think_now:
            self.last_think_time = now
            self._decide_action(player_rect, grid_snapshot, current_buff, clone_pos)
            
        self._follow_path(walls)

class Tile(pygame.sprite.Sprite):
    def __init__(self, x, y, size, color, is_door=False, text=None, font=None):
        super().__init__()
        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        if color == SEMI_YELLOW:
            self.image.set_alpha(SEMI_YELLOW[3])
            self.image.fill(YELLOW)
        else:
            self.image.fill(color)
        
        if text and font:
            text_surf = font.render(text, True, WHITE)
            text_rect = text_surf.get_rect(center=(size // 2, size // 2))
            self.image.blit(text_surf, text_rect)

        self.rect = self.image.get_rect(topleft=(x, y))
        self.is_door = is_door