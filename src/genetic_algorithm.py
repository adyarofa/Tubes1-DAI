import random
import copy
import time
from objective_function import calculate_objective


def genetic_algorithm(sizes, initial_state, capacity, population_size=50, 
                      max_iterations=100, crossover_rate=0.8, mutation_rate=0.1):
    current_state = copy.deepcopy(initial_state)
    current_heu = calculate_objective(initial_state, sizes, capacity)
    
    success_objectives_history = [current_heu]  
    avg_history = [current_heu]  
    worst_history = [current_heu]  
    objectives_history = [current_heu]  
    iteration_count = 0
    start_time = time.process_time()
    
    print(f"[{iteration_count}] State Awal. Skor: {current_heu:.4f}")
    
    population = initialize_population(sizes, initial_state, capacity, population_size)
    
    best_state = copy.deepcopy(initial_state)
    best_fitness = current_heu
    
    for iteration in range(max_iterations):
        iteration_count += 1
        
        fitnesses = []
        for state in population:
            fitness_val = calculate_objective(state, sizes, capacity)
            fitnesses.append(fitness_val)
            objectives_history.append(fitness_val)
        
        min_fitness = min(fitnesses)
        max_fitness = max(fitnesses)
        avg_fitness = sum(fitnesses) / len(fitnesses)
        min_idx = fitnesses.index(min_fitness)
        
        if min_fitness < best_fitness:
            best_state = copy.deepcopy(population[min_idx])
            best_fitness = min_fitness
            current_state = copy.deepcopy(best_state)
            current_heu = best_fitness
            print(f"[{iteration_count}] Pindah. Skor Baru: {current_heu:.4f}")
        
        success_objectives_history.append(best_fitness)
        avg_history.append(avg_fitness)
        worst_history.append(max_fitness)
        
        new_population = []
        new_population.append(copy.deepcopy(best_state))
        
        while len(new_population) < population_size:
            parent1 = tournament_selection(population, fitnesses)
            parent2 = tournament_selection(population, fitnesses)
            
            if random.random() < crossover_rate:
                offspring1, offspring2 = crossover(parent1, parent2, sizes, capacity)
            else:
                offspring1, offspring2 = copy.deepcopy(parent1), copy.deepcopy(parent2)
            
            offspring1 = mutate(offspring1, sizes, capacity, mutation_rate)
            offspring2 = mutate(offspring2, sizes, capacity, mutation_rate)
            
            new_population.append(offspring1)
            if len(new_population) < population_size:
                new_population.append(offspring2)
        
        population = new_population
    
    end_time = time.process_time()
    duration = end_time - start_time
    
    print(f"Total Iterasi: {iteration_count}")
    print(f"Durasi Pencarian: {duration:.4f} detik")
    
    return current_state, objectives_history, success_objectives_history, avg_history, worst_history


def initialize_population(sizes, initial_state, capacity, population_size):
    population = []
    
    population.append(copy.deepcopy(initial_state))
    all_items = list(sizes.keys())
    
    for _ in range(population_size - 1):
        shuffled_items = all_items.copy()
        random.shuffle(shuffled_items)
        
        state = [[]]
        container_loads = [0]
        
        for item_id in shuffled_items:
            item_size = sizes[item_id]
            placed = False
            
            for i in range(len(state)):
                if container_loads[i] + item_size <= capacity:
                    state[i].append(item_id)
                    container_loads[i] += item_size
                    placed = True
                    break
            
            if not placed:
                state.append([item_id])
                container_loads.append(item_size)
        
        population.append(state)
    
    return population


def tournament_selection(population, fitnesses, tournament_size=3):
    tournament_indices = random.sample(range(len(population)), tournament_size)
    tournament_fitnesses = [fitnesses[i] for i in tournament_indices]
    winner_idx = tournament_indices[tournament_fitnesses.index(min(tournament_fitnesses))]
    
    return copy.deepcopy(population[winner_idx])


def crossover(parent1, parent2, sizes, capacity):
    items1 = [item for container in parent1 for item in container]
    items2 = [item for container in parent2 for item in container]
    
    crossover_point = random.randint(1, len(items1) - 1)

    offspring1_items = items1[:crossover_point]
    remaining1 = [item for item in items2 if item not in offspring1_items]
    offspring1_items.extend(remaining1)
    
    offspring2_items = items2[:crossover_point]
    remaining2 = [item for item in items1 if item not in offspring2_items]
    offspring2_items.extend(remaining2)
    
    offspring1 = reconstruct_state(offspring1_items, sizes, capacity)
    offspring2 = reconstruct_state(offspring2_items, sizes, capacity)
    
    return offspring1, offspring2


def reconstruct_state(items, sizes, capacity):
    state = [[]]
    container_loads = [0]
    
    for item_id in items:
        item_size = sizes[item_id]
        placed = False
        
        for i in range(len(state)):
            if container_loads[i] + item_size <= capacity:
                state[i].append(item_id)
                container_loads[i] += item_size
                placed = True
                break
        
        if not placed:
            state.append([item_id])
            container_loads.append(item_size)
    
    return state


def mutate(state, sizes, capacity, mutation_rate):
    if random.random() > mutation_rate:
        return state
    
    new_state = copy.deepcopy(state)
    
    if len(new_state) < 2:
        return new_state
    
    mutation_type = random.choice(["move", "swap"])
    
    if mutation_type == "move":
        source_idx = random.randint(0, len(new_state) - 1)
        
        if not new_state[source_idx]:
            return new_state
        
        item_id = random.choice(new_state[source_idx])
        item_size = sizes[item_id]
        
        possible_targets = []
        for i in range(len(new_state)):
            if i != source_idx:
                current_load = sum(sizes[it] for it in new_state[i])
                if current_load + item_size <= capacity:
                    possible_targets.append(i)
        
        if possible_targets:
            dest_idx = random.choice(possible_targets)
            new_state[source_idx].remove(item_id)
            new_state[dest_idx].append(item_id)
            
            new_state = [c for c in new_state if c]
    
    elif mutation_type == "swap":
        if len(new_state) < 2:
            return new_state
        
        c1_idx, c2_idx = random.sample(range(len(new_state)), 2)
        
        if not new_state[c1_idx] or not new_state[c2_idx]:
            return new_state
        
        item1_id = random.choice(new_state[c1_idx])
        item2_id = random.choice(new_state[c2_idx])
        
        item1_size = sizes[item1_id]
        item2_size = sizes[item2_id]
        
        load1 = sum(sizes[it] for it in new_state[c1_idx])
        load2 = sum(sizes[it] for it in new_state[c2_idx])
        
        new_load1 = load1 - item1_size + item2_size
        new_load2 = load2 - item2_size + item1_size
        
        if new_load1 <= capacity and new_load2 <= capacity:
            new_state[c1_idx].remove(item1_id)
            new_state[c2_idx].remove(item2_id)
            new_state[c1_idx].append(item2_id)
            new_state[c2_idx].append(item1_id)
    
    return new_state