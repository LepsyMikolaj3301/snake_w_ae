import pygame
import math
from snake import SnakeEnv
from evolution_algo import SnakeEntity
from itertools import zip_longest


class SnakeRenderer:
    
    
    
    
    def __init__(
            self,
            snake_env_seed: int,
            num_of_games: int, 
            snake_env_size=20,
            square_screen_len = 780,
            fps = 5, 
        ) -> None:
        
        self.DIR_INDEX = {
            SnakeEnv.UP: 0,
            SnakeEnv.RIGHT_DIR: 1,
            SnakeEnv.DOWN: 2,
            SnakeEnv.LEFT_DIR: 3,
        }
          
        self.ABS_FROM_KEY = {
            pygame.K_UP: SnakeEnv.UP,
            pygame.K_RIGHT: SnakeEnv.RIGHT_DIR,
            pygame.K_DOWN: SnakeEnv.DOWN,
            pygame.K_LEFT: SnakeEnv.LEFT_DIR,
        }
        
        # redundant, but maybe usefull
        self.REL_FROM_KEY = {
            pygame.K_UP: SnakeEnv.STRAIGHT,
            pygame.K_RIGHT: SnakeEnv.RIGHT,
            pygame.K_LEFT: SnakeEnv.LEFT,
        }
        
        self.snake_env_size = snake_env_size
        self.mltpl_games = [SnakeEnv(size=snake_env_size, seed=snake_env_seed) for _ in range(num_of_games)]
            

        self.num_of_games = num_of_games
        self._calculate_games_layout()
        
        self.GRAY = (30, 30, 30)
        self.RED = (200, 50, 50) # the apple
        self.DARK_GREEN = (50, 200, 50) # for the head of the snake
        self.LIGHT_GREEN = (30, 160, 30) # for the rest of the snake
        self.square_screen_len = square_screen_len
        self.cell_width = self._calculate_cell_width(self.square_screen_len)
        self.fps = fps
        self.screen = None
        
    def _calculate_games_layout(self):
        cols = math.ceil(math.sqrt(self.num_of_games))
        rows = math.ceil(self.num_of_games / cols)
        self.games_layout = (rows, cols)
        
        
    def _calculate_cell_width(self, screen_width: int) -> int:
        rows, cols = self.games_layout
        # leave 2 pixels of space between games
        screen_width = screen_width - (max(rows, cols) * 10)
        max_game_width = screen_width // (cols * self.snake_env_size)
        max_game_height = screen_width // (rows * self.snake_env_size)
        max_cell_width = min(max_game_width, max_game_height)
        return max(1, max_cell_width)
    
    def _game_positions(self):
        positions = []
        for row in range(self.games_layout[0]):
            for col in range(self.games_layout[1]):
                positions.append((col, row))
        return positions
    
    
    def draw_games(self):
        self.screen.fill(self.GRAY)
        
        # render white lines
        for x in range(self.games_layout[1] + 1):
            x_pos = x * self.cell_width * self.snake_env_size
            pygame.draw.line(self.screen, (100, 100, 100), (x_pos, 0), (x_pos, self.square_screen_len), 2)

        for y in range(self.games_layout[0] + 1):
            y_pos = y * self.cell_width * self.snake_env_size
            pygame.draw.line(self.screen, (100, 100, 100), (0, y_pos), (self.square_screen_len, y_pos), 2)
        

        
        
        # render one game
        for game, (layout_x, layout_y) in zip(self.mltpl_games, self._game_positions(), strict=True):
            # food
            
            fx, fy = game.food
            pygame.draw.rect(
                self.screen, self.RED,
                (
                    layout_x * self.cell_width * self.snake_env_size + fx * self.cell_width,
                    layout_y * self.cell_width * self.snake_env_size + fy * self.cell_width,
                    self.cell_width,
                    self.cell_width
                )
            )

            # snake
            for i, (x, y) in enumerate(game.snake):
                color = self.DARK_GREEN if i == 0 else self.LIGHT_GREEN
                pygame.draw.rect(
                    self.screen, color,
                    (
                        layout_x * self.cell_width * self.snake_env_size + x * self.cell_width,
                        layout_y * self.cell_width * self.snake_env_size + y * self.cell_width,
                        self.cell_width,
                        self.cell_width
                    )
                )

        pygame.display.flip()
        

    def absolute_to_relative(self, current, desired):
        cur = self.DIR_INDEX[current]
        des = self.DIR_INDEX[desired]

        diff = (des - cur) % 4

        if diff == 0:
            return SnakeEnv.STRAIGHT
        elif diff == 1:
            return SnakeEnv.RIGHT
        elif diff == 3:
            return SnakeEnv.LEFT
        else:
            return None  #ignore the opposite direction
    
    def _init_single_player(self):
        pygame.key.set_repeat(0)

        self.screen = pygame.display.set_mode(
            (self.square_screen_len, self.square_screen_len)
        )
        self.clock = pygame.time.Clock()

        
    
    def __enter__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
            (self.square_screen_len, self.square_screen_len)
        )
        self.clock = pygame.time.Clock()
        return self

    def replay_entities(self, saved_entities: list[SnakeEntity], seed: int):
        
        pygame.init()
        self.screen = pygame.display.set_mode(
            (self.square_screen_len, self.square_screen_len)
        )
        self.clock = pygame.time.Clock()
        
        saved_ent_moves = [ent.moves_made.get(seed) for ent in saved_entities if ent.moves_made != None]
        
        # if any([ent == None for ent in saved_ent_moves]):
        #     print("Cannot replay - NO MOVES IN AN ENTITY")
        #     return
        
        
        for game in self.mltpl_games:
            game.reset()
        
        for everyones_move in zip_longest(*saved_ent_moves):
            pygame.event.pump()
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
            
            # print("Everyones Move", everyones_move)
            for move, game in zip(everyones_move, self.mltpl_games):
                if game.alive and move != None:
                    # print("Still alive")
                    game.step(int(move))
                else:
                    # print("Dead")
                    game.snake.clear()
                    
            self.draw_games()
            self.clock.tick(self.fps)
            
        pygame.quit()

            
        
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        pygame.quit()
        return False
    
    
    # def play_human(self):
    #     self.game.reset()
    #     running = True
    #     action = SnakeEnv.STRAIGHT
        
    #     pressed_keys = set()
    #     pending_absolute_dir = None

    #     while running and self.game.alive:
    #         for event in pygame.event.get():
                    
    #             if event.type == pygame.QUIT:
    #                 running = False

    #             elif event.type == pygame.KEYDOWN:
    #                 if event.key not in pressed_keys:
    #                     pressed_keys.add(event.key)

    #                     if event.key in self.ABS_FROM_KEY:
    #                         pending_absolute_dir = self.ABS_FROM_KEY[event.key]

    #             elif event.type == pygame.KEYUP:
    #                 pressed_keys.discard(event.key)
            
    #         action = SnakeEnv.STRAIGHT
    #         if pending_absolute_dir is not None:
    #             rel = self.absolute_to_relative(self.game.direction, pending_absolute_dir)
    #             if rel is not None:
    #                 action = rel
    #             pending_absolute_dir = None
        
    #         self.game.step(action)
    #         self.draw_game()
    #         self.clock.tick(self.fps)
            
if __name__ == "__main__":
    MOVES = [
        # model na starych wagach (kroki więcej popłacają)
        '11111111121111211111111111112111111111111121111111111112111111111111111111221100211112111111111111111100211111221111111211111111111111111121112111111111111111111211111111112112111211002111111221111111111121111120111111111111211121002111111112111111111111111112111111111111112111121112111121112201111111111111111122111111111001111111112211111110011111121112111100211111211111111111112111111111111112111111111111111111211111111111211111111111100111111111111221111111111111111112111111111111',
        '111111111221111111111111002201111112111121111211111111111111111122111111102111111111121111111111111112111111111111220022002200220022002200220022002211111111111121111111111111121111111111111111112211111111121121111111112200220022002211111111111111002200220022002200221111211111111111121111111111111112011221100220022002200220022002202111111111111111212111111111111111111221111111112111111111121111111120220022002211111111111111111121111112111111111111111111221111111112111211120111112211111002200220022002200220022002211111111111112111111111111112111111111111111111221111111111111002200220022002201111121111211111111111111111121111111111221111101111111111111111121111211111111111111111211111',
        # model na nowszych wagach (kroki mniej ważne)
        '1111111112211111111111111001111111111111122111111111111111001020202020202020202111112211111001111122111110011111221111100111112211111001111122111111001111112211111111100122112211221122112211221122112211221122112211221122112211221122112211221122112211221122112211221122112',
        '111111111211111111121111111111111111112111112111111111111111111211111211111111111111111121111211111111111111111121111211111111111111111121121111111111111111112211111111111111101211211111111111111111121112111111110111111111111112111111111211111111111111111121211111111111111111122111102111111111111121111111111111111211111111111111111121111111111211111111110111112111111121111111111111111112111111111111111111211111111111111111121111111111111111112121111111111111111112211111021111111111112111111111111112111111111111111111211111111111111211111111111111111121111111112111111111111111111211111111121111111111111111112121111111111111111112121111111111111111112111112111111111111111111211112102111111111111111121111111111112111111111111111111211111111121111111111011211111112111111111111111211111111202020201111112111111111112111111111111111111211111111111111211111111111111111121111111111111121111111111111111112111121111111111111111112211111111111011121111112111111111111111111211111111111111111121111111111111111211111111111111012111211111111111111112111111111111111111211111111111121111111111111011121111211111111111111111121111111111111111112111111111111111121110121111111111111121111111111111211111111111111111121111111111111211111111111111111121111111111211111111111111111121111111111211111111111111111121111121111111111111111112111112111111111111111111211111111111111121111111111111111112111111111111111211111111111111111121111112111111111111111111211111121111111111111111112111211111111111111111122111111111111111111211111111111111121111111111111111112111111111111111111211111111111111111121111111111211111111111111111121111111111211111111111111111121111111121111111111111111112111111112111111111111111111211111112111111111111111111211111112111111111111111111211112111111111111111111211112111111111111111111211111121111111111111111112111111211111111111111111121111111112111111111111111111211111111121111111111111111112112111111111111111112121111111111111111221111111111111111',
        # '1111111111',
        # '1111111111'
    ]
    
    senty = [SnakeEntity() for i in range(len(MOVES))]
    for se, mm in zip(senty, MOVES):
        se.moves_made = {42: mm}
    
    
    snake_renderer = SnakeRenderer(snake_env_seed=42, num_of_games=len(senty))
    snake_renderer.replay_entities(senty, seed=42)
    
    