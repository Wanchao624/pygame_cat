# main.py
import pygame, sys, os, random
from settings import *
from sprites import Player, Cat, Tile
import ai 
import codex 

DOOR_OPEN_ALPHA = 50 

class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Cat & Mouse")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 50)
        self.small_font = pygame.font.Font(None, 30)
        self.game_font = pygame.font.Font(None, 24)
        self.running = True
        
        self.game_state = "MAIN_MENU" 
        
        self.map_list = ["map1.txt", "map2.txt", "map3.txt", "map4.txt"]
        self.current_map_index = 0
        
        self.previous_game_state = None 
        self.codex_scroll_y = 0 
        
        self.codex_color_map = { 
            "WHITE": WHITE, "RED": RED, "PURPLE": PURPLE,
            "MOUSE_HOLE_COLOR": MOUSE_HOLE_COLOR,
            "PORTAL_IN_COLOR": PORTAL_IN_COLOR,
            "PLAYER_COLOR_BUFF": PLAYER_COLOR_BUFF,
            
            "YELLOW": YELLOW, "LIGHT_ORANGE": LIGHT_ORANGE,
            "CYAN_SPEED": CYAN_SPEED, "GHOST_WHITE": GHOST_WHITE,
            "GOLD_INVISIBILITY": GOLD_INVISIBILITY, "LIGHT_GREEN_PATH": LIGHT_GREEN_PATH,
            "POWER_PINK": POWER_PINK,
            "LIGHT_BLUE_FREEZE": LIGHT_BLUE_FREEZE,
            "PURPLE_GRAVITY": PURPLE_GRAVITY, 
            "DARK_GREEN_CLONE": DARK_GREEN_CLONE
        }
        
        self.map_data = []
        
        self.load_data(self.map_list[0]) 
        self.ghost_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        
        self.start_time = 0
        self.elapsed_time = 0
        
        self.empty_wall_group = pygame.sprite.Group()
        
        self.current_score = 0
        self.total_score_needed = 0
        self.all_sprites = pygame.sprite.Group()
        self.player = Player(0, 0) 
        self.cat = Cat(0, 0) 
        self.current_buff_name = "None"
        self.current_buff_timer = 0
        self.secondary_buff_name = "None"
        self.secondary_buff_timer = 0
        self.buff_yummy_timer = 0
        self.buff_ghost_timer = 0
        self.buff_speed_timer = 0
        self.buff_invisibility_timer = 0
        self.buff_pathfinder_timer = 0
        self.buff_power_timer = 0
        self.buff_clone_timer = 0
        self.buff_freeze_timer = 0
        self.buff_gravity_timer = 0
        self.clone_pos = None
        self.clone_sprite = None
        self.pathfinder_path = []
        self.cheeses_collected = 0
        self.total_cheeses = 0 
        self.cheese_list = [] 
        self.is_buffed = False
        self.exit_active = False 
        self.exit_rect = pygame.Rect(0, 0, 0, 0) 
        self.is_win = False
        self.adrenaline_bonus = 0
        self.speed_buff_bonus = 0
        self.gravity_debuff = 0

    def load_data(self, map_file_name):
        script_dir = os.path.dirname(__file__)
        self.map_path = os.path.join(script_dir, "map", map_file_name) 
        
        if not os.path.exists(self.map_path):
            print(f"错误：找不到地图文件 {map_file_name}")
            print(f"请确保 {map_file_name} 在 'map' 文件夹中。")
            self.running = False 
            return
        with open(self.map_path, 'r') as f:
            self.map_data = [line.strip() for line in f]

    def start_level(self, map_index):
        if 0 <= map_index < len(self.map_list):
            self.current_map_index = map_index
            map_name = self.map_list[self.current_map_index]
            self.load_data(map_name) 
            if not self.running: return
            self.new()                 
            self.game_state = "PLAYING"
        else:
            print(f"无效的地图索引: {map_index}")
            self.game_state = "MAIN_MENU"

    def new(self):
        self.all_sprites = pygame.sprite.Group()
        self.walls = pygame.sprite.Group()
        self.doors = pygame.sprite.Group()
        self.cheese_list = [] 
        self.mouse_holes = pygame.sprite.Group() 
        self.portal_entries = pygame.sprite.Group() 
        self.portal_map = {} 
        temp_portal_entries = {} 
        temp_portal_exits = {}   
        player_pos, cat_pos = (0,0), (0,0)
        
        cheese_locations = []
        possible_exits = []

        for r, row in enumerate(self.map_data):
            for c, char in enumerate(row):
                if char == '#':
                    tile = Tile(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, NEON_BLUE)
                    self.all_sprites.add(tile); self.walls.add(tile)
                elif char == 'D':
                    door = Tile(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, PURPLE, is_door=True)
                    self.all_sprites.add(door); self.doors.add(door)
                    if random.choice([True, False]): self.walls.add(door)
                    else: door.image.set_alpha(DOOR_OPEN_ALPHA)
                elif char == 'C':
                    cheese_locations.append((c, r)) 
                elif char == 'P':
                    player_pos = (c * TILE_SIZE + 5, r * TILE_SIZE + 5)
                
                elif char == 'E':
                    possible_exits.append(pygame.Rect(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, TILE_SIZE))
                
                elif char == 'H': 
                    hole = Tile(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, MOUSE_HOLE_COLOR)
                    self.all_sprites.add(hole); self.mouse_holes.add(hole) 
                
                elif char in ['1', '2', '3']:
                    portal_in = Tile(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, PORTAL_IN_COLOR, text=char, font=self.small_font)
                    self.all_sprites.add(portal_in); self.portal_entries.add(portal_in)
                    temp_portal_entries[char] = portal_in 
                elif char in ['a', 'b', 'c']:
                    exit_id = {'a':'1', 'b':'2', 'c':'3'}.get(char)
                    portal_out = Tile(c * TILE_SIZE, r * TILE_SIZE, TILE_SIZE, PORTAL_OUT_COLOR, text=char, font=self.small_font)
                    self.all_sprites.add(portal_out)
                    temp_portal_exits[exit_id] = (c * TILE_SIZE + 5, r * TILE_SIZE + 5)
        
        if possible_exits:
            self.exit_rect = random.choice(possible_exits)
        else:
            self.exit_rect = pygame.Rect(0, 0, 0, 0)
        
        self.total_score_needed = 0
        
        if self.current_map_index == 0:
            spawn_count = 5
        elif self.current_map_index in [1, 2]:
            spawn_count = 6
        elif self.current_map_index == 3:
            spawn_count = 7
        else:
            spawn_count = 5
        
        spawn_count = min(spawn_count, len(cheese_locations))
        self.total_cheeses = spawn_count
        
        selected_locations = random.sample(cheese_locations, spawn_count)
        
        all_buff_keys = [k for k in CHEESE_TYPES.keys() if k not in ["SMALL", "YUMMY"]]
        
        if spawn_count >= 2:
            loc = selected_locations.pop()
            data = CHEESE_TYPES["SMALL"]
            score = random.choice([2, 3]) 
            self.cheese_list.append(self._create_cheese_sprite(loc, data, score))
            self.total_score_needed += score
            
            loc = selected_locations.pop()
            data = CHEESE_TYPES["YUMMY"]
            score = 5 
            self.cheese_list.append(self._create_cheese_sprite(loc, data, score))
            self.total_score_needed += score
            
            remaining_spawn_count = spawn_count - 2
            if remaining_spawn_count > 0:
                

                count_to_sample = min(len(all_buff_keys), remaining_spawn_count)
                buff_keys_sample = random.sample(all_buff_keys, k=count_to_sample)

                
                for key in buff_keys_sample:
                    loc = selected_locations.pop()
                    data = CHEESE_TYPES[key]
                    score = random.choice([2, 3]) 
                    self.cheese_list.append(self._create_cheese_sprite(loc, data, score))
                    self.total_score_needed += score
                    
        elif spawn_count == 1:
            loc = selected_locations.pop()
            data = CHEESE_TYPES["SMALL"]
            score = random.choice([2, 3]) 
            self.cheese_list.append(self._create_cheese_sprite(loc, data, score))
            self.total_score_needed += score


        random.shuffle(self.cheese_list); self.cheeses_collected = 0
        
        self.current_score = 0
        
        self.current_buff_name = "None"
        self.current_buff_timer = 0
        self.secondary_buff_name = "None"
        self.secondary_buff_timer = 0
        self.buff_yummy_timer = 0
        self.buff_ghost_timer = 0
        self.buff_speed_timer = 0
        self.buff_invisibility_timer = 0
        self.buff_pathfinder_timer = 0
        self.buff_power_timer = 0
        self.buff_clone_timer = 0
        self.buff_freeze_timer = 0
        self.buff_gravity_timer = 0
        
        self.clone_pos = None
        if self.clone_sprite:
            self.clone_sprite.kill()
            self.clone_sprite = None
        self.pathfinder_path = []
        
        for entry_id, entry_sprite in temp_portal_entries.items():
            if entry_id in temp_portal_exits:
                self.portal_map[entry_sprite] = temp_portal_exits[entry_id]
        self.player_can_teleport = True 
        
        self.current_player_speed = PLAYER_BASE_SPEED
        self.is_buffed = False
        self.player = Player(player_pos[0], player_pos[1])
        
        floor_tiles = [(c, r) for r, row in enumerate(self.map_data) for c, char in enumerate(row) if char in ['.', 'C', 'P']]
        if floor_tiles:
            player_tile = (self.player.rect.x // TILE_SIZE, self.player.rect.y // TILE_SIZE)
            spawn_options = [pos for pos in floor_tiles if pos != player_tile]
            if spawn_options:
                cat_spawn_pos = random.choice(spawn_options)
                self.cat = Cat(cat_spawn_pos[0] * TILE_SIZE + 5, cat_spawn_pos[1] * TILE_SIZE + 5)
                self.all_sprites.add(self.cat)
            else:
                self.cat = Cat(player_pos[0], player_pos[1])
                self.all_sprites.add(self.cat)
        else:
            self.cat = Cat(0,0)
            self.all_sprites.add(self.cat)
            
        self.is_win = False; self.exit_active = False
        
        self.life_death_counter = 0 
        self.was_in_extreme_danger = False 
        self.danger_exposure_timer = 0
        
        self.adrenaline_bonus = 0
        self.speed_buff_bonus = 0
        self.gravity_debuff = 0
        
        self.start_time = pygame.time.get_ticks() 
        self.elapsed_time = 0

    def _create_cheese_sprite(self, loc_tuple, data, score):
        c, r = loc_tuple
        size = TILE_SIZE + data["size_inflate"]
        pos_x = c * TILE_SIZE + (TILE_SIZE - size) // 2
        pos_y = r * TILE_SIZE + (TILE_SIZE - size) // 2
        cheese_sprite = Tile(pos_x, pos_y, size, data["color"])
        return { "sprite": cheese_sprite, "data": data, "score": score }
    
    def _create_grid_snapshot(self):
        grid = [[0 for x in range(MAZE_WIDTH)] for y in range(MAZE_HEIGHT)]
        for wall in self.walls:
            grid_x = wall.rect.x // TILE_SIZE; grid_y = wall.rect.y // TILE_SIZE
            if 0 <= grid_y < MAZE_HEIGHT and 0 <= grid_x < MAZE_WIDTH: grid[grid_y][grid_x] = 1
        for hole in self.mouse_holes:
            grid_x = hole.rect.x // TILE_SIZE; grid_y = hole.rect.y // TILE_SIZE
            if 0 <= grid_y < MAZE_HEIGHT and 0 <= grid_x < MAZE_WIDTH: grid[grid_y][grid_x] = 1
        for portal in self.portal_entries:
            grid_x = portal.rect.x // TILE_SIZE; grid_y = portal.rect.y // TILE_SIZE
            if 0 <= grid_y < MAZE_HEIGHT and 0 <= grid_x < MAZE_WIDTH: grid[grid_y][grid_x] = 1
        return grid

    def run(self):
        while self.running:
            self.clock.tick(60)
            self.events()
            if self.game_state == "PLAYING":
                self.update()
            self.draw()

    def events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT: self.running = False
            
            if self.game_state == "MAIN_MENU":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE: self.running = False
                    if event.key == pygame.K_RETURN: self.start_level(0) 
                    if event.key == pygame.K_TAB:
                        self.previous_game_state = "MAIN_MENU"
                        self.game_state = "CODEX"; self.codex_scroll_y = 0
                    if event.key == pygame.K_1: self.start_level(0)
                    if event.key == pygame.K_2: self.start_level(1)
                    if event.key == pygame.K_3: self.start_level(2)
                    if event.key == pygame.K_4: self.start_level(3)
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if self.play_button_rect.collidepoint(event.pos): self.start_level(0) 
                    if self.quit_button_rect.collidepoint(event.pos): self.running = False
                    if self.codex_button_rect.collidepoint(event.pos):
                        self.previous_game_state = "MAIN_MENU" 
                        self.game_state = "CODEX"; self.codex_scroll_y = 0 
            
            elif self.game_state == "PLAYING":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE: self.game_state = "MAIN_MENU"
                    if event.key == pygame.K_F5: self.start_level(self.current_map_index)
                    if event.key == pygame.K_TAB:
                        self.previous_game_state = "PLAYING" 
                        self.game_state = "CODEX"; self.codex_scroll_y = 0 
                    
                    if event.key == pygame.K_LEFT or event.key == pygame.K_a: self.player.speed_x = -self.current_player_speed
                    if event.key == pygame.K_RIGHT or event.key == pygame.K_d: self.player.speed_x = self.current_player_speed
                    if event.key == pygame.K_UP or event.key == pygame.K_w: self.player.speed_y = -self.current_player_speed
                    if event.key == pygame.K_DOWN or event.key == pygame.K_s: self.player.speed_y = self.current_player_speed
                    
                    if event.key == pygame.K_SPACE:
                        door_action_done = False
                        for door in self.doors:
                            if self.player.rect.colliderect(door.rect.inflate(TILE_SIZE, TILE_SIZE)):
                                if door in self.walls: 
                                    self.walls.remove(door); door.image.set_alpha(DOOR_OPEN_ALPHA) 
                                else: 
                                    self.walls.add(door); door.image.set_alpha(255)
                                door_action_done = True
                                break 
                        
                        if not door_action_done and self.player_can_teleport:
                            original_player_rect = self.player.rect
                            self.player.rect = self.player.rect.inflate(-10, -10)
                            hit_portal_list = pygame.sprite.spritecollide(self.player, self.portal_entries, False)
                            self.player.rect = original_player_rect 
                            
                            if hit_portal_list:
                                hit_portal = hit_portal_list[0] 
                                if hit_portal in self.portal_map:
                                    self.player.rect.topleft = self.portal_map[hit_portal] 
                                    self.player_can_teleport = False
                                    
                if event.type == pygame.KEYUP:
                    if (event.key == pygame.K_LEFT or event.key == pygame.K_a) and self.player.speed_x < 0: self.player.speed_x = 0
                    if (event.key == pygame.K_RIGHT or event.key == pygame.K_d) and self.player.speed_x > 0: self.player.speed_x = 0
                    if (event.key == pygame.K_UP or event.key == pygame.K_w) and self.player.speed_y < 0: self.player.speed_y = 0
                    if (event.key == pygame.K_DOWN or event.key == pygame.K_s) and self.player.speed_y > 0: self.player.speed_y = 0
            
            elif self.game_state == "GAME_OVER":
                 if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE: self.game_state = "MAIN_MENU"
                    if event.key == pygame.K_F5:
                        self.start_level(self.current_map_index)
            
            elif self.game_state == "LEVEL_COMPLETE":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE: 
                        self.game_state = "MAIN_MENU"
                    if event.key == pygame.K_F5: 
                        self.start_level(self.current_map_index)
                    if event.key == pygame.K_RETURN: 
                        self.start_level(self.current_map_index + 1)

            elif self.game_state == "CODEX":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_TAB or event.key == pygame.K_RETURN:
                        if self.previous_game_state == "MAIN_MENU": self.start_level(0)
                        else: self.game_state = "PLAYING" 
                    elif event.key == pygame.K_ESCAPE: self.game_state = self.previous_game_state 
                    elif event.key == pygame.K_UP: self.codex_scroll_y = max(self.codex_scroll_y - 30, 0)
                    elif event.key == pygame.K_DOWN: self.codex_scroll_y += 30
                    
                    if event.key == pygame.K_1: self.start_level(0)
                    if event.key == pygame.K_2: self.start_level(1)
                    if event.key == pygame.K_3: self.start_level(2)
                    if event.key == pygame.K_4: self.start_level(3)
                        
                if event.type == pygame.MOUSEWHEEL:
                    if event.y > 0: self.codex_scroll_y = max(self.codex_scroll_y - 30, 0)
                    elif event.y < 0: self.codex_scroll_y += 30

    def update(self):
        if self.game_state == "PLAYING":
            
            dt = self.clock.get_time()
            self.elapsed_time = (pygame.time.get_ticks() - self.start_time) // 1000
            
            if self.buff_yummy_timer > 0: self.buff_yummy_timer -= dt
            if self.buff_ghost_timer > 0: self.buff_ghost_timer -= dt
            if self.buff_speed_timer > 0: self.buff_speed_timer -= dt
            if self.buff_invisibility_timer > 0: self.buff_invisibility_timer -= dt
            if self.buff_pathfinder_timer > 0: self.buff_pathfinder_timer -= dt
            if self.buff_power_timer > 0: self.buff_power_timer -= dt
            if self.buff_freeze_timer > 0: self.buff_freeze_timer -= dt
            if self.buff_gravity_timer > 0: self.buff_gravity_timer -= dt
            
            grid_snapshot = self._create_grid_snapshot()

            if self.buff_clone_timer > 0: 
                self.buff_clone_timer -= dt
            else:
                if self.clone_sprite:
                    self.clone_sprite.kill()
                    self.clone_sprite = None
                    self.clone_pos = None
            
            if self.clone_sprite and self.cat.rect.colliderect(self.clone_sprite.rect):
                self.clone_sprite.kill()
                self.clone_pos = self.cat._get_random_wander_target(grid_snapshot)
                if self.clone_pos:
                    px = self.clone_pos[0] * TILE_SIZE
                    py = self.clone_pos[1] * TILE_SIZE
                    self.clone_sprite = Tile(px + 5, py + 5, TILE_SIZE - 10, WHITE)
                    self.all_sprites.add(self.clone_sprite)
                else:
                    self.clone_sprite = None

            if self.buff_power_timer > 0:
                self.current_buff_name = "POWER"
                self.current_buff_timer = self.buff_power_timer
            elif self.buff_ghost_timer > 0:
                self.current_buff_name = "GHOST"
                self.current_buff_timer = self.buff_ghost_timer
            elif self.buff_freeze_timer > 0:
                self.current_buff_name = "FREEZE"
                self.current_buff_timer = self.buff_freeze_timer
            elif self.buff_clone_timer > 0:
                self.current_buff_name = "CLONE"
                self.current_buff_timer = self.buff_clone_timer
            elif self.buff_invisibility_timer > 0:
                self.current_buff_name = "INVISIBILITY"
                self.current_buff_timer = self.buff_invisibility_timer
            elif self.buff_gravity_timer > 0:
                self.current_buff_name = "GRAVITY"
                self.current_buff_timer = self.buff_gravity_timer
            elif self.buff_speed_timer > 0:
                self.current_buff_name = "SPEED"
                self.current_buff_timer = self.buff_speed_timer
            elif self.buff_pathfinder_timer > 0:
                self.current_buff_name = "PATHFINDER"
                self.current_buff_timer = self.buff_pathfinder_timer
            elif self.buff_yummy_timer > 0:
                self.current_buff_name = "YUMMY"
                self.current_buff_timer = self.buff_yummy_timer
            else:
                self.current_buff_name = "None"
                self.current_buff_timer = 0
                
            self.secondary_buff_name = "None"
            self.secondary_buff_timer = 0
            if self.buff_power_timer > 0 and self.current_buff_name != "POWER":
                self.secondary_buff_name = "POWER"
                self.secondary_buff_timer = self.buff_power_timer
            elif self.buff_ghost_timer > 0 and self.current_buff_name != "GHOST":
                self.secondary_buff_name = "GHOST"
                self.secondary_buff_timer = self.buff_ghost_timer
            elif self.buff_freeze_timer > 0 and self.current_buff_name != "FREEZE":
                self.secondary_buff_name = "FREEZE"
                self.secondary_buff_timer = self.buff_freeze_timer
            elif self.buff_clone_timer > 0 and self.current_buff_name != "CLONE":
                self.secondary_buff_name = "CLONE"
                self.secondary_buff_timer = self.buff_clone_timer
            elif self.buff_invisibility_timer > 0 and self.current_buff_name != "INVISIBILITY":
                self.secondary_buff_name = "INVISIBILITY"
                self.secondary_buff_timer = self.buff_invisibility_timer
            elif self.buff_gravity_timer > 0 and self.current_buff_name != "GRAVITY":
                self.secondary_buff_name = "GRAVITY"
                self.secondary_buff_timer = self.buff_gravity_timer
            elif self.buff_speed_timer > 0 and self.current_buff_name != "SPEED":
                self.secondary_buff_name = "SPEED"
                self.secondary_buff_timer = self.buff_speed_timer
            elif self.buff_pathfinder_timer > 0 and self.current_buff_name != "PATHFINDER":
                self.secondary_buff_name = "PATHFINDER"
                self.secondary_buff_timer = self.buff_pathfinder_timer
            elif self.buff_yummy_timer > 0 and self.current_buff_name != "YUMMY":
                self.secondary_buff_name = "YUMMY"
                self.secondary_buff_timer = self.buff_yummy_timer
            
            distance = 999 
            if self.cat and self.cat.ai_state == "HUNTING" and self.cat.current_path:
                distance = len(self.cat.current_path)
            self.adrenaline_bonus = 0
            self.is_buffed = False
            if distance <= 5:
                self.adrenaline_bonus = PLAYER_BUFF_LIMIT
                self.is_buffed = True
            elif distance <= 10:
                self.adrenaline_bonus = PLAYER_BUFF_TENSE
                self.is_buffed = True
            self.speed_buff_bonus = 0
            if self.buff_speed_timer > 0:
                self.speed_buff_bonus = SPEED_BUFF_BONUS
                if self.adrenaline_bonus > 0:
                    self.speed_buff_bonus *= 2
            self.current_player_speed = PLAYER_BASE_SPEED + self.adrenaline_bonus + self.speed_buff_bonus
            self.gravity_debuff = GRAVITY_DEBUFF if self.buff_gravity_timer > 0 else 0
            
            if self.player.speed_x > 0: self.player.speed_x = self.current_player_speed
            elif self.player.speed_x < 0: self.player.speed_x = -self.current_player_speed
            if self.player.speed_y > 0: self.player.speed_y = self.current_player_speed
            elif self.player.speed_y < 0: self.player.speed_y = -self.current_player_speed
            
            if distance <= 5:
                self.danger_exposure_timer += dt
                if self.danger_exposure_timer >= 1000:
                    self.was_in_extreme_danger = True 
            else:
                self.danger_exposure_timer = 0
                if self.was_in_extreme_danger and distance > 10:
                    self.life_death_counter += 1
                    self.was_in_extreme_danger = False
            
            is_ghost = self.buff_ghost_timer > 0
            is_power = self.buff_power_timer > 0
            is_clone_active = self.buff_clone_timer > 0
            is_invisibility = self.buff_invisibility_timer > 0
            
            if self.buff_pathfinder_timer > 0 and self.cheeses_collected < self.total_cheeses:
                start_pos = (self.player.rect.centerx // TILE_SIZE, self.player.rect.centery // TILE_SIZE)
                target_cheese = self.cheese_list[self.cheeses_collected]["sprite"]
                end_pos = (target_cheese.rect.centerx // TILE_SIZE, target_cheese.rect.centery // TILE_SIZE)
                self.pathfinder_path = ai.find_path(grid_snapshot, start_pos, end_pos)
            else:
                self.pathfinder_path = []
            
            self.player.update(self.walls if not is_ghost else self.empty_wall_group, 
                               self.is_buffed, 
                               is_power, 
                               is_ghost, 
                               is_clone_active or is_invisibility)
            
            self.cat.update(self.player.rect, self.walls, grid_snapshot, self.current_buff_name, self.current_buff_timer, self.clone_pos)

            if self.cheeses_collected < self.total_cheeses:
                current_cheese_data = self.cheese_list[self.cheeses_collected]
                current_cheese_sprite = current_cheese_data["sprite"]
                if self.player.rect.colliderect(current_cheese_sprite.rect):
                    self.current_score += current_cheese_data["score"] 
                    buff_name = current_cheese_data["data"]["buff"]
                    
                    if buff_name == "YUMMY": self.buff_yummy_timer = random.randint(YUMMY_DURATION_MIN, YUMMY_DURATION_MAX)
                    if buff_name == "GHOST": self.buff_ghost_timer = GHOST_DURATION
                    if buff_name == "SPEED": self.buff_speed_timer = SPEED_BOOST_DURATION
                    if buff_name == "INVISIBILITY": self.buff_invisibility_timer = INVISIBILITY_DURATION
                    if buff_name == "PATHFINDER": self.buff_pathfinder_timer = PATHFINDER_DURATION
                    if buff_name == "POWER": self.buff_power_timer = POWER_DURATION
                    if buff_name == "FREEZE": self.buff_freeze_timer = FREEZE_DURATION
                    if buff_name == "GRAVITY": self.buff_gravity_timer = GRAVITY_DURATION
                    if buff_name == "CLONE": 
                        self.buff_clone_timer = CLONE_DURATION
                        if self.clone_sprite:
                            self.clone_sprite.kill()
                        self.clone_pos = self.cat._get_random_wander_target(grid_snapshot)
                        if self.clone_pos:
                            px = self.clone_pos[0] * TILE_SIZE
                            py = self.clone_pos[1] * TILE_SIZE
                            self.clone_sprite = Tile(px + 5, py + 5, TILE_SIZE - 10, WHITE)
                            self.all_sprites.add(self.clone_sprite)

                    self.cheeses_collected += 1

            if self.cheeses_collected == self.total_cheeses:
                self.exit_active = True
            
            if not self.player_can_teleport:
                original_player_rect = self.player.rect
                self.player.rect = self.player.rect.inflate(-10, -10)
                if not pygame.sprite.spritecollideany(self.player, self.portal_entries):
                    self.player_can_teleport = True
                self.player.rect = original_player_rect
            
            player_won = self.exit_active and self.player.rect.colliderect(self.exit_rect)
            player_lost = pygame.sprite.collide_rect(self.player, self.cat)

            if self.buff_power_timer > 0:
                player_lost = False 

            if player_lost:
                self.is_win = False
                self.game_state = "GAME_OVER"
            
            elif player_won:
                self.is_win = True
                if self.current_map_index + 1 < len(self.map_list):
                    self.game_state = "LEVEL_COMPLETE" 
                else:
                    self.game_state = "GAME_OVER" 

    def _draw_text_wrapped(self, text, font, color, rect, y_offset):
        words = text.split(' '); lines = []; current_line = ""
        for word in words:
            test_line = current_line + word + " "
            if font.size(test_line)[0] <= rect.width: current_line = test_line
            else: lines.append(current_line); current_line = word + " " 
        lines.append(current_line) 
        for line in lines:
            if y_offset > SCREEN_HEIGHT: break
            if y_offset >= rect.top: 
                line_surf = font.render(line, True, color)
                self.screen.blit(line_surf, (rect.x, y_offset))
            y_offset += font.get_linesize() 
        return y_offset

    def _draw_codex(self):
        pause_surface = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        pause_surface.fill((0, 0, 0, 180)) 
        self.screen.blit(pause_surface, (0, 0))
        title_text = self.font.render("--- CODEX ---", True, WHITE)
        self.screen.blit(title_text, (SCREEN_WIDTH/2 - title_text.get_width()/2, 30))
        sub_text_str = "Press TAB/ENTER to Resume/Start" if self.previous_game_state == "MAIN_MENU" else "Press TAB/ENTER to Resume"
        sub_text = self.small_font.render(sub_text_str, True, GREY)
        self.screen.blit(sub_text, (SCREEN_WIDTH/2 - sub_text.get_width()/2, 80))
        y_offset = 150 - self.codex_scroll_y 
        for entry in codex.CODEX_ENTRIES:
            if y_offset > SCREEN_HEIGHT: break
            if entry["type"] == "header":
                if y_offset >= 120:
                    header_surf = self.small_font.render(entry["text"], True, NEON_BLUE)
                    self.screen.blit(header_surf, (50, y_offset))
                y_offset += 40
            elif entry["type"] == "entry":
                if y_offset >= 120:
                    title_surf = self.game_font.render(f"- {entry['title']}:", True, WHITE)
                    self.screen.blit(title_surf, (80, y_offset))
                desc_rect = pygame.Rect(100, 120, SCREEN_WIDTH - 200, SCREEN_HEIGHT)
                y_offset = self._draw_text_wrapped(entry["description"], self.game_font, GREY, desc_rect, y_offset + 25)
                y_offset += 10 
            elif entry["type"] == "color_entry":
                if y_offset >= 120:
                    color = self.codex_color_map.get(entry["color_name"], WHITE)
                    pygame.draw.rect(self.screen, color, (80, y_offset, 20, 20))
                    title_surf = self.game_font.render(f"- {entry['title']}:", True, WHITE)
                    self.screen.blit(title_surf, (110, y_offset))
                desc_rect = pygame.Rect(100, 120, SCREEN_WIDTH - 200, SCREEN_HEIGHT)
                y_offset = self._draw_text_wrapped(entry["description"], self.game_font, GREY, desc_rect, y_offset + 25)
                y_offset += 10 
            elif entry["type"] == "spacer":
                y_offset += 30

    def draw(self):
        self.ghost_surface.fill((0, 0, 0, GHOST_OVERLAY_ALPHA))
        self.screen.blit(self.ghost_surface, (0, 0))
        
        if self.game_state in ["PLAYING", "GAME_OVER", "LEVEL_COMPLETE"]:
            for sprite in self.all_sprites:
                self.screen.blit(sprite.image, sprite.rect)
            
            if self.cheeses_collected < self.total_cheeses:
                current_cheese = self.cheese_list[self.cheeses_collected]["sprite"]
                self.screen.blit(current_cheese.image, current_cheese.rect)
            if self.cheeses_collected + 1 < self.total_cheeses:
                next_cheese_data = self.cheese_list[self.cheeses_collected + 1]
                next_cheese = next_cheese_data["sprite"]
                next_color = next_cheese_data["data"]["color"]
                temp_surf = pygame.Surface(next_cheese.rect.size, pygame.SRCALPHA)
                temp_surf.fill((next_color[0], next_color[1], next_color[2], 80)) 
                self.screen.blit(temp_surf, next_cheese.rect.topleft)
            if self.exit_active:
                pygame.draw.rect(self.screen, GREEN, self.exit_rect)

            if self.pathfinder_path:
                for grid_x, grid_y in self.pathfinder_path:
                    pixel_x = grid_x * TILE_SIZE + TILE_SIZE // 2
                    pixel_y = grid_y * TILE_SIZE + TILE_SIZE // 2
                    pygame.draw.circle(self.screen, LIGHT_GREEN_PATH, (pixel_x, pixel_y), 3)
            
            self.screen.blit(self.player.image, self.player.image_rect)

            score_text = f"Score: {self.current_score} / {self.total_score_needed}"
            self.screen.blit(self.game_font.render(score_text, True, WHITE), (10, 10))
            
            time_text = f"Time: {self.elapsed_time}s"
            time_surf = self.game_font.render(time_text, True, WHITE)
            time_rect = time_surf.get_rect(topright=(SCREEN_WIDTH - 10, 10))
            self.screen.blit(time_surf, time_rect)
            
            danger_text = f"Near Misses: {self.life_death_counter}" 
            danger_surf = self.game_font.render(danger_text, True, WHITE)
            danger_rect = danger_surf.get_rect(topright=(SCREEN_WIDTH - 10, 35))
            self.screen.blit(danger_surf, danger_rect)

            map_text = f"Map: {self.current_map_index + 1} / {len(self.map_list)}"
            map_surf = self.game_font.render(map_text, True, WHITE)
            self.screen.blit(map_surf, (SCREEN_WIDTH // 2 - map_surf.get_width() // 2, 10))
            
            buff_text = f"Buff: {self.current_buff_name}"
            buff_timer_text = f"Time: {(self.current_buff_timer / 1000):.1f}s" 
            buff_color = WHITE 
            if self.current_buff_name != "None" and self.current_buff_name != "Basic":
                data = CHEESE_TYPES.get(self.current_buff_name)
                if data:
                    buff_color = data["color"] 
            self.screen.blit(self.game_font.render(buff_text, True, buff_color), (10, 30))
            if self.current_buff_timer > 0:
                self.screen.blit(self.game_font.render(buff_timer_text, True, buff_color), (10, 50))
            
            if self.secondary_buff_name != "None":
                sec_buff_text = f"Buff 2: {self.secondary_buff_name}"
                sec_buff_timer_text = f"Time: {(self.secondary_buff_timer / 1000):.1f}s"
                
                sec_buff_color = WHITE
                data = CHEESE_TYPES.get(self.secondary_buff_name)
                if data:
                    sec_buff_color = data["color"]

                sec_buff_surf = self.game_font.render(sec_buff_text, True, sec_buff_color)
                sec_buff_rect = sec_buff_surf.get_rect(topright=(SCREEN_WIDTH - 10, 60))
                self.screen.blit(sec_buff_surf, sec_buff_rect)
                
                sec_timer_surf = self.game_font.render(sec_buff_timer_text, True, sec_buff_color)
                sec_timer_rect = sec_timer_surf.get_rect(topright=(SCREEN_WIDTH - 10, 85))
                self.screen.blit(sec_timer_surf, sec_timer_rect)

            current_buff_str = "None"; current_score_str = "N/A"
            current_buff_color = WHITE 
            
            if self.cheeses_collected < self.total_cheeses:
                current_data = self.cheese_list[self.cheeses_collected]
                current_buff_str = current_data["data"]["buff"]
                current_score_str = f"+{current_data['score']}"
                if current_buff_str != "Basic" and current_buff_str != "None":
                    current_buff_color = current_data["data"]["color"]
            
            next_buff_str = "None"; next_score_str = "N/A"
            
            if self.cheeses_collected + 1 < self.total_cheeses:
                next_data = self.cheese_list[self.cheeses_collected + 1]
                next_buff_str = next_data["data"]["buff"]
                next_score_str = f"+{next_data['score']}"
            
            current_cheese_text = f"Current: {current_buff_str} ({current_score_str})"
            next_cheese_text = f"Next: {next_buff_str} ({next_score_str})"
            
            self.screen.blit(self.game_font.render(current_cheese_text, True, current_buff_color), (10, 80))
            self.screen.blit(self.game_font.render(next_cheese_text, True, GREY), (10, 100))

            if self.cat:
                if self.cat.ai_state == "FLEEING":
                    status_text, status_color = "FLEEING!", POWER_PINK
                elif self.cat.ai_state == "HUNTING" and self.cat.current_path:
                    path_len = len(self.cat.current_path)
                    if path_len <= 5: status_text, status_color = "DANGER! (5 steps)", WARN_COLOR_CLOSE
                    elif path_len <= 10: status_text, status_color = "Warning! (10 steps)", WARN_COLOR_MEDIUM
                    elif path_len <= 20: status_text, status_color = "Alert (20 steps)", WARN_COLOR_FAR
                    else: status_text, status_color = "Calm (20+ steps)", WHITE
                else: status_text, status_color = "Wandering", GREY
                
                if not (status_color == WARN_COLOR_CLOSE and pygame.time.get_ticks() % 1000 < 500):
                    status_surf = self.game_font.render(status_text, True, status_color)
                    self.screen.blit(status_surf, (10, 130))
                
                player_speed_display = f"Player Speed: {PLAYER_BASE_SPEED}"
                if self.adrenaline_bonus > 0:
                    player_speed_display += f" (+{self.adrenaline_bonus})"
                if self.speed_buff_bonus > 0:
                    player_speed_display += f" (+{self.speed_buff_bonus})"
                player_speed_text = self.game_font.render(player_speed_display, True, WHITE)
                self.screen.blit(player_speed_text, (10, 160))
                
                cat_speed_base = 0
                if self.cat.ai_state == "HUNTING": cat_speed_base = CAT_HUNTING_SPEED
                elif self.cat.ai_state == "WANDERING": cat_speed_base = CAT_WANDERING_SPEED
                elif self.cat.ai_state == "FLEEING": cat_speed_base = CAT_FLEEING_SPEED
                
                cat_speed_display = f"Cat Speed: {cat_speed_base}"
                if self.gravity_debuff < 0:
                    cat_speed_display += f" ({self.gravity_debuff})"
                cat_speed_text = self.game_font.render(cat_speed_display, True, WHITE)
                self.screen.blit(cat_speed_text, (10, 180))

                if self.cat.current_path:
                    path_color = RED if self.cat.ai_state != "FLEEING" else POWER_PINK
                    for grid_x, grid_y in self.cat.current_path:
                        pixel_x = grid_x * TILE_SIZE + TILE_SIZE // 2
                        pixel_y = grid_y * TILE_SIZE + TILE_SIZE // 2
                        pygame.draw.circle(self.screen, path_color, (pixel_x, pixel_y), 2)
            
            if self.game_state == "PLAYING":
                tab_text = self.game_font.render("Press TAB for Pause/Help", True, GREY)
                tab_rect = tab_text.get_rect(bottomright=(SCREEN_WIDTH - 10, SCREEN_HEIGHT - 10))
                self.screen.blit(tab_text, tab_rect)
            
            if self.game_state == "GAME_OVER" or self.game_state == "LEVEL_COMPLETE":
                msg = ""; sub_msg = ""; color = RED 
                if self.is_win:
                    color = GREEN
                    is_final_level_win = (self.current_map_index + 1 >= len(self.map_list))
                    if self.game_state == "LEVEL_COMPLETE" and not is_final_level_win:
                        msg = f"MAP {self.current_map_index + 1} COMPLETE!"
                        sub_msg = "Press ENTER for next level, ESC for Menu"
                    else: 
                        msg = "VICTORY!" 
                        sub_msg = "Press F5 to Restart, ESC for Menu"
                else:
                    msg = "GAME OVER"
                    color = RED
                    sub_msg = "Press F5 to Restart, ESC for Menu"
                
                text = self.font.render(msg, True, color)
                text_rect = text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 - 20))
                self.screen.blit(text, text_rect)
                sub_text = self.small_font.render(sub_msg, True, WHITE)
                sub_rect = sub_text.get_rect(center=(SCREEN_WIDTH/2, SCREEN_HEIGHT/2 + 30))
                self.screen.blit(sub_text, sub_rect)

        elif self.game_state == "MAIN_MENU":
            self.screen.fill(BLACK) 
            title_text = self.font.render("Cat & Mouse", True, WHITE)
            self.screen.blit(title_text, (SCREEN_WIDTH/2 - title_text.get_width()/2, 150))
            mouse_pos = pygame.mouse.get_pos()
            self.play_button_rect = pygame.Rect(SCREEN_WIDTH/2 - 100, 250, 200, 50)
            self.codex_button_rect = pygame.Rect(SCREEN_WIDTH/2 - 100, 320, 200, 50)
            self.quit_button_rect = pygame.Rect(SCREEN_WIDTH/2 - 100, 390, 200, 50)
            play_color = WHITE if self.play_button_rect.collidepoint(mouse_pos) else GREY
            quit_color = WHITE if self.quit_button_rect.collidepoint(mouse_pos) else GREY
            codex_color = WHITE if self.codex_button_rect.collidepoint(mouse_pos) else GREY
            pygame.draw.rect(self.screen, play_color, self.play_button_rect, 2)
            play_text = self.small_font.render("New Game", True, play_color)
            self.screen.blit(play_text, (self.play_button_rect.centerx - play_text.get_width()/2, self.play_button_rect.centery - play_text.get_height()/2))
            pygame.draw.rect(self.screen, codex_color, self.codex_button_rect, 2)
            codex_text = self.small_font.render("Codex / Help", True, codex_color)
            self.screen.blit(codex_text, (self.codex_button_rect.centerx - codex_text.get_width()/2, self.codex_button_rect.centery - codex_text.get_height()/2))
            pygame.draw.rect(self.screen, quit_color, self.quit_button_rect, 2)
            quit_text = self.small_font.render("Quit", True, quit_color)
            self.screen.blit(quit_text, (self.quit_button_rect.centerx - quit_text.get_width()/2, self.quit_button_rect.centery - quit_text.get_height()/2))
            
            shortcut_text = self.small_font.render("Press 1-4 to start level", True, GREY)
            self.screen.blit(shortcut_text, (SCREEN_WIDTH/2 - shortcut_text.get_width()/2, 460))
            
            tab_text = self.small_font.render("Press TAB for Help/Codex", True, GREY)
            self.screen.blit(tab_text, (SCREEN_WIDTH/2 - tab_text.get_width()/2, 490))
        
        elif self.game_state == "CODEX":
            if self.previous_game_state != "MAIN_MENU": 
                for sprite in self.all_sprites:
                    self.screen.blit(sprite.image, sprite.rect)
                self.screen.blit(self.player.image, self.player.image_rect)
            self._draw_codex()
        
        pygame.display.flip()

if __name__ == '__main__':
    game = Game()
    game.run()
    pygame.quit()
    sys.exit()