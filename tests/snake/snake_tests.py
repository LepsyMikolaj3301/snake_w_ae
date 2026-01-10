from snake import SnakeEnv, deque


def test_reset_deterministic():
    g1 = SnakeEnv(size=10, seed=42)
    g2 = SnakeEnv(size=10, seed=42)

    s1 = g1.reset()
    s2 = g2.reset()

    assert g1.snake == g2.snake
    assert g1.food == g2.food
    assert g1.direction == g2.direction
    assert s1 == s2
    
def test_step_straight_moves_forward():
    game = SnakeEnv(size=10, seed=1)
    game.reset()

    head_before = game.snake[0]
    direction = game.direction

    state, reward, done = game.step(SnakeEnv.STRAIGHT)

    dx, dy = direction
    expected = (head_before[0] + dx, head_before[1] + dy)

    assert game.snake[0] == expected
    assert not done

def test_wall_collision():
    game = SnakeEnv(size=5, seed=1)
    game.reset()

    # ustaw węża przy ścianie
    game.snake = deque([(0, 0)])
    game.direction = SnakeEnv.LEFT_DIR

    _, reward, done = game.step(SnakeEnv.STRAIGHT)

    assert done
    assert reward < 0
    assert not game.alive
    
def test_eat_food():
    game = SnakeEnv(size=10, seed=1)
    game.reset()

    head = game.snake[0]
    dx, dy = game.direction
    game.food = (head[0] + dx, head[1] + dy)

    _, reward, done = game.step(SnakeEnv.STRAIGHT)

    assert reward > 0
    assert game.score == 1
    assert len(game.snake) == 2
    assert not done


