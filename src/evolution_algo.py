from snake import SnakeEnv    
import numpy as np
from dataclasses import dataclass, field
import multiprocessing as mp
import heapq
from consts import DATA_PATH
import pickle
import copy
import random
from consts import DRUGS


class SnakeEntity:

    def __init__(self) -> None:
        self.weights: list[np.ndarray] = [np.random.randn(13, 24), np.random.randn(24, 3)]
        self.fitness: float = 0.0
        self.moves_made = None
    
    # Kodowanie
    def act_func(self, state):
        # wejście (stan gry)
        # stan gry -- względne czujniki od głowy węża (wektor 1x13)
        x = np.array(state)
        # 1 warstwa ukryta (24 neuronów)
        hidden_1 = np.tanh(x @ self.weights[0])
        output = hidden_1 @ self.weights[1]
        # warstwa wyjściowa -> argmax z wektora 3x1 -> jako kierunek ruchu snake'a
        return int(np.argmax(output))
    
def save_snake_entity(entity: SnakeEntity, filename: str):
    filepath = DATA_PATH + "/" + filename
    with open(filepath, 'wb') as f:
        pickle.dump(entity, f)

def load_snake_entity(filename: str) -> SnakeEntity:
    filepath = DATA_PATH + "/" + filename
    with open(filepath, 'rb') as f:
        return pickle.load(f)



def entity_score(game: SnakeEnv):
    # Ocena osobników - Wenży
    return (
        # nagroda za zjedzone jabłka w grze
        (DRUGS["apples_eaten"] * game.apples_eaten)
        # kara za wykonywanie kroków
        + (DRUGS["steps"] * game.steps)
        # kara za wykonanie za dużo kroków bez zdobycia jedzenia
        + (DRUGS["stagnation"] * game.stagnation)
        # # kara za zginięcie
        + (DRUGS["collision"] * game.collision_dead)
        # nagroda za zbliżanie się do jedzenia
        + (DRUGS["distance_to_food"] * game.food_closer_times)
        # dodatkowe kumulatywne punkty per step
        # + (game.cumulative_points)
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
        log_to_json = False
    ) -> None:
        self.seeds = seeds
        self.population_size = population_size
        self.population = self._init_population(population_size)
        self.process_num = process_num or mp.cpu_count() - 1
        print(f"CPU USED: {self.process_num}")
        self.snapshot_every = snapshot_every
        self.best_generations_n_entities = {}
        self.log_to_file = log_to_json
        
                
    # Wybór populacji początkowej (randn genomu)
    @staticmethod
    def _init_population(population_size):
        return [SnakeEntity() for _ in range(population_size)]
    
    # Mutacja
    @staticmethod
    def mutate(entity: SnakeEntity, rate=0.05, sigma=0.3):
        for w in entity.weights:
            # prob of mutating
            mask = np.random.rand(*w.shape) < rate
            # mutating by random normal value
            w += mask * np.random.randn(*w.shape) * sigma
        return entity

        
    def evaluate_population(self, gen):
        save_moves = True if gen % self.snapshot_every == 0 else False
        
        with mp.Pool(self.process_num) as pool:
            try:
                jobs = [(g, self.seeds, save_moves) for g in self.population]
                output = pool.map(entity_test, jobs)
            except Exception as e:
                print("Error in pool: ", e)
        
        for g, (f, mm) in zip(self.population, output):
            g.fitness = f
            g.moves_made = mm
    
    # krzyzowanie 
    def crossover(self, population):
        # new pop
        new_pop = []

        for pop in population:
            for pop in population[::-1]:
                new_pop.append(np.mean(pop.weights, pop.weights))
        return new_pop
    

    
    def next_generation(self, population: list[SnakeEntity]) -> list[SnakeEntity]:
        # SELEKCJA OSOBNIKÓW (elityzm oraz mutacja)
        # sortowanie populacji po fitnesie
        population_sorted = sorted(population, key=lambda g: g.fitness, reverse=True)
        ELITE_COUNT = max(1, int(0.05 * self.population_size))
        new_population = [copy.deepcopy(g) for g in population_sorted[:ELITE_COUNT]]
        
        
        # last parent
        last_parent = None
        while len(new_population) < self.population_size:
            # wybieranie losowo 2 osobników z top 50% do krzyżowania
            parent = random.choice(population_sorted[:len(population_sorted)//2])
            child = self.mutate(parent)
            new_population.append(child)
        
        return new_population
    
    def log_generation(self, gen, n_best_snakes_num=1):
        n_best_snakes = heapq.nlargest(n_best_snakes_num, self.population, key=lambda g: g.fitness)
        print(f"Gen {gen}: best fitness {n_best_snakes[0].fitness:.2f}")
        print(f"Made moves: {n_best_snakes[0].moves_made}")
        print("N_largets moves_made:")
        for n in range(5):
            print(n_best_snakes[n].moves_made)
        
        if gen % self.snapshot_every == 0:
            # self.best_generations_n_entities[gen] = n_best_snakes
            if self.log_to_file:
                for i, snake in enumerate(n_best_snakes):
                    save_snake_entity(snake, f"best_gen_{gen}_snake_{i}.pkl")
                
    def evolve(self, generations, n_best_snakes_num):
        for gen in range(generations):
            self.evaluate_population(gen)
            self.log_generation(gen, n_best_snakes_num=n_best_snakes_num)
            self.population = self.next_generation(self.population)

# Ale NIESTETY
# Nic nie przebije Cyklu Hamiltona w Przejściu Gry Snake...


if __name__ == "__main__":
    snake_evol = SnakeEvolution(
        seeds=[42],
        population_size=500,
        # process_num=4,
        snapshot_every=1)
    
    snake_evol.evolve(25, 16)
    
    print("mimimimimi")