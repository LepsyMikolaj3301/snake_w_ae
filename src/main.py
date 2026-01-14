from evolution_algo import SnakeEvolution, SnakeEntity
import time

GAMES_NUM = 16
SEED = 42
POPULATION_SIZE = 500
EPOCHS = 5
SNAPSHOT_EVERY = 1
MAX_MOVES_WITHOUT_FOOD = 150

def main():
    
    
    snake_evol = SnakeEvolution(
        seeds=[SEED],
        population_size=POPULATION_SIZE,
        # process_num=4,
        snapshot_every=SNAPSHOT_EVERY)
    
    snake_evol.evolve(EPOCHS, GAMES_NUM)
    
    from utils import SnakeRenderer
    
    print("GENERACJE")
    print([n.moves_made for n in snake_evol.best_generations_n_entities[0]])
    
    def visualize_generations(generations_moves: dict[int, list[SnakeEntity]]):
        snake_renderer = SnakeRenderer(snake_env_seed=42, num_of_games=GAMES_NUM)
        for gen, snake_ent_list in generations_moves.items():
            print(f"Generacja: {gen}")
            print(f"Najlepszy w generacji | f. fitness: {snake_ent_list[0].fitness:.2f}")
            snake_renderer.replay_entities(snake_ent_list, seed=SEED)
            time.sleep(1)
    visualize_generations(snake_evol.best_generations_n_entities)

    # Ale NIESTETY
        # Nic nie przebije Cyklu Hamiltona w Przejściu Gry Snake...

    print("FAJRANT")

if __name__ == "__main__":
    main()
