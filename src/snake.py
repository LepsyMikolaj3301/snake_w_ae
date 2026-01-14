import random
from collections import deque
from typing import Tuple, List, Literal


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
        self.snake = deque([(cx, cy), (cx, cy-1), (cx, cy-2), (cx, cy-3)])
        self.score = 0
        self.steps = 0
        self.steps_without_food = 0
        self.cumulative_points = 0.0
        
        self.alive = True
        self.collision_dead = 0
        self.apples_eaten = 0
        self.stagnation = 0
        self.food_closer_times = 0
        
        
        
        self._spawn_food()
        self.current_food_dist = self._calc_distance_from_head_to_food()
        self.previous_food_dist = self._calc_distance_from_head_to_food()
        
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
            # WARUNEK STOPU (główny)
            self.alive = False
            self.collision_dead = 1
            return self.get_state(), self.cumulative_points, True

        self.snake.appendleft(new_head)

        # Jedzenie
        if new_head == self.food:
            self.score += 5
            self.steps_without_food = 0
            self.apples_eaten += 1
            self._spawn_food()
        else:
            self.snake.pop()

        # zmiana odleglosci do jedzenia
        self.previous_food_dist = self.current_food_dist
        self.current_food_dist = self._calc_distance_from_head_to_food()
        
        if self.previous_food_dist - self.current_food_dist > 0:
            self.food_closer_times += 1
        
        # Kara za stagnację
        if self.steps_without_food > self.max_steps_without_food:
            # Warunek stopu!!
            self.alive = False
            self.stagnation += 10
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
        
        food_up    = self.food[1] < head[1]
        food_down  = self.food[1] > head[1]
        food_left  = self.food[0] > head[0]
        food_right = self.food[0] > head[0]

        return [
            float(danger_straight),
            float(danger_left),
            float(danger_right),
            float(dir_up),
            float(dir_down),
            float(dir_left),
            float(dir_right),
            float(food_up),
            float(food_down),
            float(food_left),
            float(food_right),
            food_dx,
            food_dy,
            
            
        ]

    # ------------------------
    # Internal helpers
    # ------------------------
    def _calc_distance_from_head_to_food(self) -> float:
        head = self.snake[0]
        return (abs(self.food[0] - head[0]) + abs(self.food[1] - head[1])) / self.size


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


            

# def main():
    
#     snake_renderer = SnakeRenderer(SnakeEnv(20, 42), fps=7)
    
#     snake_renderer.play_human()
    
#     print("Score:", snake_renderer.game.score)


# if __name__ == "__main__":
#     main()
