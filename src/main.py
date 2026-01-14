from evolution_algo import SnakeEvolution, SnakeEntity, load_snake_entity
import time

GAMES_NUM = 16
SEED = 42
POPULATION_SIZE = 500
EPOCHS = 250
SNAPSHOT_EVERY = 25
MAX_MOVES_WITHOUT_FOOD = 150

def main():
    
    
    snake_evol = SnakeEvolution(
        seeds=[SEED],
        population_size=POPULATION_SIZE,
        # process_num=4,
        snapshot_every=SNAPSHOT_EVERY,
        log_to_json=True)
    
    # snake_evol.evolve(EPOCHS, GAMES_NUM)
    
    from utils import SnakeRenderer
    
    def visualize_generations(generations_moves: dict[int, list[SnakeEntity]], skip_n_gens=0):
        snake_renderer = SnakeRenderer(snake_env_seed=42, num_of_games=GAMES_NUM)
        for gen, snake_ent_list in generations_moves.items():
            if skip_n_gens > 0:
                skip_n_gens -= 1
                continue
            print(f"Generacja: {gen}")
            print(f"Najlepszy w generacji | f. fitness: {snake_ent_list[0].fitness:.2f}")
            snake_renderer.replay_entities(snake_ent_list, seed=SEED)
            time.sleep(1)
            
    def read_saved_generations_from_grave() -> dict[int, list[SnakeEntity]]:
        from_grave_dict = {}
        for log_gen in range(0, EPOCHS, SNAPSHOT_EVERY):
            from_grave_dict[log_gen] = [load_snake_entity(f"best_gen_{log_gen}_snake_{ent_num}.pkl") for ent_num in range(GAMES_NUM)] 
        return from_grave_dict
            
    
    visualize_generations(read_saved_generations_from_grave(), 5)

    # Ale NIESTETY
        # Nic nie przebije Cyklu Hamiltona w Przejściu Gry Snake...

    print("FAJRANT")

if __name__ == "__main__":
    main()
