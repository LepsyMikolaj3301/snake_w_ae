from snake import SnakeEnv    
import numpy as np
from dataclasses import dataclass, field
import multiprocessing as mp
import heapq

DRUGS = {
    "steps": 0.01,
    "steps_no_food": 0.3,
    "death_penalty": -0.5
}

class SnakeEntity:

    def __init__(self) -> None:
        self.weights: list[np.ndarray] = [np.random.randn(9, 12), np.random.randn(12, 3)]
        self.fitness: float = 0.0
        self.moves_made = None
    
    # Kontroler
    def act_func(self, state):
        # wejście (stan gry)
        # stan gry -- względne czujniki od głowy węża (wektor 1x9)
        x = np.array(state)
        # 1 warstwa ukryta (12 neuronów)
        hidden_1 = np.tanh(x @ self.weights[0])
        output = hidden_1 @ self.weights[1]
        # warstwa wyjściowa -> argmax z wektora 3x1 -> jako kierunek ruchu snake'a
        return int(np.argmax(output))


def entity_score(game: SnakeEnv):
    return (
        # nagroda za wynik w grze
        game.score
        # kara za wykonywanie kroków
        - (DRUGS["steps"] * game.steps)
        # kara za wykonanie za dużo kroków bez zdobycia jedzenia
        # - (DRUGS["steps_no_food"] * game.steps_without_food)
        # # kara za zginięcie
        # + (DRUGS["death_penalty"] * game.score if not game.alive else game.score)
        # dodatkowe kumulatywne punkty per step
        + (game.cumulative_points)
    )
    
def entity_test(args):
    entity, seeds, save_moves = args
    total_score = 0
    moves_made = {} if save_moves else None
    for seed in seeds:
        game = SnakeEnv(seed=seed, save_moves=save_moves)
        game.reset()
        while game.alive:
            action = entity.act_func(game.get_state())
            game.step(action)
        
        if save_moves:
            moves_made[seed] = game.moves_made
        total_score += entity_score(game)
    
    return (
        total_score / len(seeds),
        moves_made if save_moves else None
    )

class SnakeEvolution:
    
    def __init__(
        self,
        seeds: list[int],
        population_size: int,
        process_num: int | None = None,
        snapshot_every: int = 10,
    ) -> None:
        self.seeds = seeds
        self.population_size = population_size
        self.population = self._init_population(population_size)
        self.process_num = process_num or mp.cpu_count()
        self.snapshot_every = snapshot_every
        self.best_generations_moves = {}
        
    
    @staticmethod
    def _init_population(population_size):
        return [SnakeEntity() for _ in range(population_size)]
    
    @staticmethod
    def mutate(entity: SnakeEntity, rate=0.05, sigma=0.3):
        for w in entity.weights:
            mask = np.random.rand(*w.shape) < rate
            w += mask * np.random.randn(*w.shape) * sigma
        return entity

        
    def evaluate_population(self, gen):
        save_moves = True if gen % self.snapshot_every == 0 else False
        
        with mp.Pool(self.process_num) as pool:
            jobs = [(g, self.seeds, save_moves) for g in self.population]
            output = pool.map(entity_test, jobs)

        for g, (f, mm) in zip(self.population, output):
            g.fitness = f
            g.moves_made = mm
    
    def next_generation(self, population: list[SnakeEntity]) -> list[SnakeEntity]:
        thebest = max(population, key=lambda g: g.fitness)
        new_population = [self.mutate(thebest) for _ in range(self.population_size)]
        return new_population
    
    def log_generation(self, gen, n_best_snakes_num=1):
        n_best_snakes = heapq.nlargest(n_best_snakes_num, self.population, key=lambda g: g.fitness)
        print(f"Gen {gen}: best fitness {n_best_snakes[0].fitness:.2f}")
        print(f"Made moves: {n_best_snakes[0].moves_made}")
        
        if gen % self.snapshot_every == 0:
            self.best_generations_moves[gen] = [nbs.moves_made for nbs in n_best_snakes]
            
    def evolve(self, generations):
        for gen in range(generations):
            self.evaluate_population(gen)
            self.log_generation(gen)
            self.population = self.next_generation(self.population)


if __name__ == "__main__":
    snake_evol = SnakeEvolution(
        seeds=[42, 32],
        population_size=100,
        process_num=4,
        snapshot_every=2)
    
    snake_evol.evolve(150)
    print("mimimimimi")