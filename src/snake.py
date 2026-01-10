import random
from collections import deque
from typing import Tuple, List, Literal
import pygame
import math

# Snake napisany przy pomocy AI
class SnakeEnv:
    # Akcje względne
    LEFT = 0
    STRAIGHT = 1
    RIGHT = 2

    # Kierunki absolutne (x, y)
    UP = (0, -1)
    RIGHT_DIR = (1, 0)
    DOWN = (0, 1)
    LEFT_DIR = (-1, 0)

    DIR_ORDER = [UP, RIGHT_DIR, DOWN, LEFT_DIR]

    def __init__(
        self,
        size: int = 20,
        seed: int | None = None,
        max_steps_without_food: int = 100,
        save_moves: bool = False
    ):
        self.size = size
        self.seed = seed
        self.rng = random.Random(seed)
        self.max_steps_without_food = max_steps_without_food
        self.cumulative_points = 0.0
        self.save_moves = save_moves
        self.moves_made = ""
        self.reset()

    # ------------------------
    # Public API
    # ------------------------

    def reset(self) -> List[float]:
        self.direction = self.rng.choice(self.DIR_ORDER)
        cx = self.size // 2
        cy = self.size // 2
        self.snake = deque([(cx, cy)])
        self.score = 0
        self.steps = 0
        self.steps_without_food = 0
        self.cumulative_points = 0.0
        self.alive = True
        self._spawn_food()
        return self.get_state()

    def step(self, action: int) -> Tuple[List[float], float, bool]:
        if not self.alive:
            raise RuntimeError("Game is over. Call reset().")

        if self.save_moves:
            self.moves_made += str(action)     
        
        self._update_direction(action)
        new_head = self._next_head_position()

        self.steps += 1
        self.steps_without_food += 1


        # Kolizja
        if self._is_collision(new_head):
            self.alive = False
            self.cumulative_points -= 20
            return self.get_state(), self.cumulative_points, True

        self.snake.appendleft(new_head)

        # Jedzenie
        if new_head == self.food:
            self.score += 5
            self.steps_without_food = 0
            self.cumulative_points += 10.0
            self._spawn_food()
        else:
            self.snake.pop()

        # Kara za stagnację
        if self.steps_without_food > self.max_steps_without_food:
            self.alive = False
            self.cumulative_points -= 10
            return self.get_state(), self.cumulative_points, True

        return self.get_state(), self.steps, False

    # ------------------------
    # State representation
    # ------------------------

    def get_state(self) -> List[float]:
        head = self.snake[0]

        danger_straight = self._danger(self.direction)
        danger_left = self._danger(self._turn_left(self.direction))
        danger_right = self._danger(self._turn_right(self.direction))

        dir_up = self.direction == self.UP
        dir_down = self.direction == self.DOWN
        dir_left = self.direction == self.LEFT_DIR
        dir_right = self.direction == self.RIGHT_DIR

        food_dx = (self.food[0] - head[0]) / self.size
        food_dy = (self.food[1] - head[1]) / self.size

        return [
            float(danger_straight),
            float(danger_left),
            float(danger_right),
            float(dir_up),
            float(dir_down),
            float(dir_left),
            float(dir_right),
            food_dx,
            food_dy,
        ]

    # ------------------------
    # Internal helpers
    # ------------------------

    def _spawn_food(self) -> None:
        free = [
            (x, y)
            for x in range(self.size)
            for y in range(self.size)
            if (x, y) not in self.snake
        ]
        if not free:
            self.alive = False
            return
        self.food = self.rng.choice(free)

    def _update_direction(self, action: int) -> None:
        if action == self.LEFT:
            self.direction = self._turn_left(self.direction)
        elif action == self.RIGHT:
            self.direction = self._turn_right(self.direction)
        elif action == self.STRAIGHT:
            pass
        else:
            raise ValueError(f"Invalid action: {action}")

    def _next_head_position(self) -> Tuple[int, int]:
        hx, hy = self.snake[0]
        dx, dy = self.direction
        return hx + dx, hy + dy

    def _is_collision(self, pos: Tuple[int, int]) -> bool:
        x, y = pos
        return (
            x < 0
            or x >= self.size
            or y < 0
            or y >= self.size
            or pos in self.snake
        )

    def _danger(self, direction: Tuple[int, int]) -> bool:
        hx, hy = self.snake[0]
        dx, dy = direction
        return self._is_collision((hx + dx, hy + dy))

    @staticmethod
    def _turn_left(direction: Tuple[int, int]) -> Tuple[int, int]:
        idx = SnakeEnv.DIR_ORDER.index(direction)
        return SnakeEnv.DIR_ORDER[(idx - 1) % 4]

    @staticmethod
    def _turn_right(direction: Tuple[int, int]) -> Tuple[int, int]:
        idx = SnakeEnv.DIR_ORDER.index(direction)
        return SnakeEnv.DIR_ORDER[(idx + 1) % 4]


# if __name__ == "__main__":
#     game = SnakeEnv(size=10, seed=42)

#     state = game.reset()
#     print("Initial state:", state)

#     while game.alive:
#         action = random.choice([game.LEFT, game.STRAIGHT, game.RIGHT])
#         state, reward, done = game.step(action)

#         print(
#             f"Head={game.snake[0]} "
#             f"Food={game.food} "
#             f"Dir={game.direction} "
#             f"Reward={reward}"
#         )

#         if done:
#             break

#     print("Game over. Score:", game.score)

class SnakeRenderer:
    
    
    
    
    def __init__(
            self, 
            snake_env: list[SnakeEnv] | SnakeEnv,
            square_screen_len = 720,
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
        
        if not isinstance(snake_env, list):
            self.games = [snake_env]
        else:
            self.games = snake_env
        self.num_of_games = len(self.games)
        self._calculate_games_layout()
        
        self.GRAY = (30, 30, 30)
        self.RED = (200, 50, 50) # the apple
        self.DARK_GREEN = (50, 200, 50) # for the head of the snake
        self.LIGHT_GREEN = (30, 160, 30) # for the rest of the snake
        self.square_screen_len = square_screen_len
        self.cell_width = self._calculate_cell_width(self.square_screen_len, self.square_screen_len)
        self.fps = fps
        self.screen = None
        
    def _calculate_games_layout(self):
        cols = math.ceil(math.sqrt(self.num_of_games))
        rows = math.ceil(self.num_of_games / cols)
        self.games_layout = (rows, cols)
        
        
    def _calculate_cell_width(self, screen_width: int) -> int:
        rows, cols = self.games_layout
        max_game_width = screen_width // cols
        max_game_height = screen_width // rows
        max_cell_width = min(max_game_width, max_game_height)
        return max(1, max_cell_width)
    
    
    def draw_games(self):
        self.screen.fill(self.GRAY)

        # food
        fx, fy = self.game.food
        pygame.draw.rect(
            self.screen, self.RED,
            (fx * self.cell_width, fy * self.cell_width, self.cell_width, self.cell_width)
        )

        # snake
        for i, (x, y) in enumerate(self.game.snake):
            color = self.DARK_GREEN if i == 0 else self.LIGHT_GREEN
            pygame.draw.rect(
                self.screen, color,
                (x * self.cell_width, y * self.cell_width, self.cell_width, self.cell_width)
            )

        pygame.display.flip()
        
    # def draw_games(self, )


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
            (self.game.size * self.cell_width, self.game.size * self.cell_width)
        )
        self.clock = pygame.time.Clock()

        
    
    def __enter__(self):
        pygame.init()
        self.screen = pygame.display.set_mode(
        (self.games.size * CELL, game.size * CELL)
    )
        self.clock = pygame.time.Clock()

    def replay_saved_moves(self, saved_moves: str):
        pass
        
    def __exit__(self):
        pygame.quit()

    def play_human(self):
        self.game.reset()
        running = True
        action = SnakeEnv.STRAIGHT
        
        pressed_keys = set()
        pending_absolute_dir = None

        while running and self.game.alive:
            for event in pygame.event.get():
                    
                if event.type == pygame.QUIT:
                    running = False

                elif event.type == pygame.KEYDOWN:
                    if event.key not in pressed_keys:
                        pressed_keys.add(event.key)

                        if event.key in self.ABS_FROM_KEY:
                            pending_absolute_dir = self.ABS_FROM_KEY[event.key]

                elif event.type == pygame.KEYUP:
                    pressed_keys.discard(event.key)
            
            action = SnakeEnv.STRAIGHT
            if pending_absolute_dir is not None:
                rel = self.absolute_to_relative(self.game.direction, pending_absolute_dir)
                if rel is not None:
                    action = rel
                pending_absolute_dir = None
        
            self.game.step(action)
            self.draw_game()
            self.clock.tick(self.fps)
            

# def main():
    
#     snake_renderer = SnakeRenderer(SnakeEnv(20, 42), fps=7)
    
#     snake_renderer.play_human()
    
#     print("Score:", snake_renderer.game.score)


# if __name__ == "__main__":
#     main()
