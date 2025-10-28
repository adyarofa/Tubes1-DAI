import random
import time
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from first_fit import first_fit

def genetic_algorithm(kapasitas_kontainer, barang, population_size=50, max_iterations=100, 
                     crossover_rate=0.8, mutation_rate=0.1, obj_function=None):
    start_time = time.time()
    
    population = initialize_population(kapasitas_kontainer, barang, population_size)
    avg_fitness_history = []
    best_fitness_history = []
    best_obj_history = []
    best_containers_history = []
    best_solution = None
    best_fitness = float('inf') 
    
    initial_state = population[0]
    
    for iteration in range(max_iterations):
        fitnesses = []
        for solution in population:
            loads = []
            for container in solution:
                load = sum(next(b[1] for b in barang if b[0] == item) for item in container)
                loads.append(load)
            
            fitness_val = obj_function(kapasitas_kontainer, len(solution), loads)
            fitnesses.append(fitness_val)
        
        best_idx = fitnesses.index(min(fitnesses))  
        current_best = population[best_idx]
        current_best_fitness = fitnesses[best_idx]
        
        if current_best_fitness < best_fitness:
            best_solution = current_best
            best_fitness = current_best_fitness
        
        avg_fitness = sum(fitnesses) / len(fitnesses)
        avg_fitness_history.append(avg_fitness)
        best_fitness_history.append(min(fitnesses))
        best_obj_history.append(current_best_fitness)
        best_containers_history.append(len(current_best))
        
        new_population = []
        new_population.append(current_best)
        
        while len(new_population) < population_size:
            parent1, parent2 = select_parents(population, fitnesses, minimize=True)
            offspring1, offspring2 = crossover(parent1, parent2, kapasitas_kontainer, barang, crossover_rate)
            offspring1 = mutate(offspring1, kapasitas_kontainer, barang, mutation_rate)
            offspring2 = mutate(offspring2, kapasitas_kontainer, barang, mutation_rate)
            
            new_population.append(offspring1)
            if len(new_population) < population_size:
                new_population.append(offspring2)
        
        population = new_population
        
        if (iteration + 1) % 10 == 0:
            print(f"Iteration {iteration + 1}/{max_iterations}, Best obj value: {best_fitness:.4f}, Containers: {len(best_solution)}")
    
    end_time = time.time()
    duration = end_time - start_time
    
    best_loads = []
    for container in best_solution:
        load = sum(next(b[1] for b in barang if b[0] == item) for item in container)
        best_loads.append(load)
    
    return {
        'initial_state': initial_state,
        'final_state': best_solution,
        'best_fitness': best_fitness,
        'best_solution': best_solution,
        'best_loads': best_loads,
        'num_containers': len(best_solution),
        'avg_fitness_history': avg_fitness_history,
        'best_fitness_history': best_fitness_history,
        'best_obj_history': best_obj_history,
        'best_containers_history': best_containers_history,
        'duration': duration
    }

def initialize_population(kapasitas_kontainer, barang, population_size):
    population = []
    
    _, first_fit_solution, _ = first_fit(kapasitas_kontainer, barang)
    population.append(first_fit_solution)
    
    for _ in range(population_size - 1):
        all_items = [item[0] for item in barang]
        random.shuffle(all_items)
        solution = [[]]
        container_loads = [0]
        
        for item in all_items:
            item_size = next(b[1] for b in barang if b[0] == item)
            placed = False
            
            for i in range(len(solution)):
                if container_loads[i] + item_size <= kapasitas_kontainer:
                    solution[i].append(item)
                    container_loads[i] += item_size
                    placed = True
                    break
            
            if not placed:
                solution.append([item])
                container_loads.append(item_size)
        
        solution = [container for container in solution if container]
        population.append(solution)
    
    return population

def select_parents(population, fitnesses, minimize=True):
    parents = []
    
    for _ in range(2):
        tournament_size = 3
        tournament_indices = random.sample(range(len(fitnesses)), tournament_size)
        tournament_fitnesses = [fitnesses[i] for i in tournament_indices]
        
        if minimize:
            winner_idx = tournament_indices[tournament_fitnesses.index(min(tournament_fitnesses))]
        else:
            winner_idx = tournament_indices[tournament_fitnesses.index(max(tournament_fitnesses))]
            
        parents.append(population[winner_idx])
        
    return parents

def crossover(parent1, parent2, kapasitas_kontainer, barang, crossover_rate=0.8):
    if random.random() > crossover_rate:
        return parent1, parent2
    
    items1 = [item for container in parent1 for item in container]
    items2 = [item for container in parent2 for item in container]
    
    crossover_point = random.randint(1, len(items1) - 1)

    offspring1_items = items1[:crossover_point]
    remaining1 = [item for item in items2 if item not in offspring1_items]
    offspring1_items.extend(remaining1)
    
    offspring2_items = items2[:crossover_point]
    remaining2 = [item for item in items1 if item not in offspring2_items]
    offspring2_items.extend(remaining2)
    
    offspring1 = reconstruct_solution(offspring1_items, kapasitas_kontainer, barang)
    offspring2 = reconstruct_solution(offspring2_items, kapasitas_kontainer, barang)
    
    return offspring1, offspring2

def reconstruct_solution(items, kapasitas_kontainer, barang):
    solution = [[]]
    container_loads = [0]
    
    for item in items:
        item_size = next(b[1] for b in barang if b[0] == item)
        placed = False
        
        for i in range(len(solution)):
            if container_loads[i] + item_size <= kapasitas_kontainer:
                solution[i].append(item)
                container_loads[i] += item_size
                placed = True
                break
        
        if not placed:
            solution.append([item])
            container_loads.append(item_size)
    
    solution = [container for container in solution if container]
    
    return solution

def mutate(solution, kapasitas_kontainer, barang, mutation_rate=0.1):
    if random.random() > mutation_rate:
        return solution
    
    mutation_type = random.choice(["swap", "move"])
    
    if mutation_type == "swap" and len(solution) > 1:
        bin1, bin2 = random.sample(range(len(solution)), 2)
        
        if solution[bin1] and solution[bin2]:
            item1_idx = random.randint(0, len(solution[bin1]) - 1)
            item1 = solution[bin1][item1_idx]
            item1_size = next(b[1] for b in barang if b[0] == item1)
            
            item2_idx = random.randint(0, len(solution[bin2]) - 1)
            item2 = solution[bin2][item2_idx]
            item2_size = next(b[1] for b in barang if b[0] == item2)
            
            solution[bin1].pop(item1_idx)
            solution[bin2].pop(item2_idx)
            
            bin1_load = sum(next(b[1] for b in barang if b[0] == item) for item in solution[bin1])
            bin2_load = sum(next(b[1] for b in barang if b[0] == item) for item in solution[bin2])
            
            if bin1_load + item2_size <= kapasitas_kontainer and bin2_load + item1_size <= kapasitas_kontainer:
                solution[bin1].append(item2)
                solution[bin2].append(item1)
            else:
                solution[bin1].append(item1)
                solution[bin2].append(item2)
    
    elif mutation_type == "move" and len(solution) > 1:
        source_bin = random.randint(0, len(solution) - 1)
        
        if solution[source_bin]:
            item_idx = random.randint(0, len(solution[source_bin]) - 1)
            item = solution[source_bin][item_idx]
            item_size = next(b[1] for b in barang if b[0] == item)
            solution[source_bin].pop(item_idx)
            
            possible_targets = list(range(len(solution)))
            possible_targets.remove(source_bin)
            
            if possible_targets:
                target_bin = random.choice(possible_targets)
                target_load = sum(next(b[1] for b in barang if b[0] == i) for i in solution[target_bin])
                
                if target_load + item_size <= kapasitas_kontainer:
                    solution[target_bin].append(item)
                else:
                    solution[source_bin].append(item)
            else:
                solution[source_bin].append(item)
    
    solution = [container for container in solution if container]
    return solution

def visualize_best_solution(solution, kapasitas_kontainer, barang):
    num_bins = len(solution)
    bin_loads = []
    
    for container in solution:
        load = sum(next(b[1] for b in barang if b[0] == item) for item in container)
        bin_loads.append(load)

    fig, axes = plt.subplots(1, num_bins, figsize=(15, 5))
    plt.suptitle("Best Packing", fontsize=16)

    if num_bins == 1:
        axes = [axes]
    
    colors = {
        "BRG001": "#FF7F0E",  
        "BRG002": "#1F77B4",  
        "BRG003": "#1F77B4",  
        "BRG004": "#1F77B4",  
        "BRG005": "#FF7F0E",  
        "BRG006": "#1F77B4", 
        "BRG007": "#1F77B4", 
    }
    
    for i, bin_items in enumerate(solution):
        ax = axes[i]
        
        ax.set_ylim(0, 100)
        ax.set_xlim(0, 1)
        ax.set_title(f"Bin {i+1}\nTotal: {bin_loads[i]}")
        ax.set_xticks([])
        bottom = 0
        
        bin_items_sorted = sorted(bin_items, 
                                key=lambda x: next(b[1] for b in barang if b[0] == x), 
                                reverse=True)
        
        for item_id in bin_items_sorted:
            item_size = next(b[1] for b in barang if b[0] == item_id)
            rect = patches.Rectangle((0.1, bottom), 0.8, item_size, 
                                    edgecolor='black', 
                                    facecolor=colors.get(item_id, 'gray'),
                                    alpha=0.7)
            ax.add_patch(rect)
            ax.text(0.5, bottom + item_size/2, item_id, 
                   ha='center', va='center', fontweight='bold')
            
            bottom += item_size
        ax.axhline(y=kapasitas_kontainer, color='red', linestyle='--')
    
    plt.tight_layout(rect=[0, 0, 1, 0.95]) 
    
    return fig

def run_ga_with_params(kapasitas_kontainer, barang, obj_function, 
                      population_size=50, max_iterations=100, mutation_rate=0.1):
    result = genetic_algorithm(
        kapasitas_kontainer=kapasitas_kontainer,
        barang=barang,
        population_size=population_size,
        max_iterations=max_iterations,
        mutation_rate=mutation_rate,
        obj_function=obj_function
    )
    
    fig = visualize_best_solution(result['best_solution'], kapasitas_kontainer, barang)
    return result, fig

def run_experiment(kapasitas_kontainer, barang, obj_function, population_sizes, max_iterations_list, mutation_rates, num_runs=3):
    import os
    os.makedirs("outputs", exist_ok=True)
    
    results = {
        'population_size_fixed': {},
        'max_iterations_fixed': {},
        'mutation_rate_comparison': {}
    }
    
    default_population_size = population_sizes[0]  
    
    print("\nEksperimen 1: Fixed Population Size, Varying Max Iterations")
    print(f"Population Size: {default_population_size}")
    
    for max_iter in max_iterations_list:
        print(f"\nRunning with Max Iterations = {max_iter}")
        run_results = []
        
        for run in range(num_runs):
            print(f"  Run {run+1}/{num_runs}...")
            result = genetic_algorithm(
                kapasitas_kontainer=kapasitas_kontainer,
                barang=barang,
                population_size=default_population_size,
                max_iterations=max_iter,
                mutation_rate=mutation_rates[0],  
                obj_function=obj_function
            )
            
            if run == 0: 
                best_fig = visualize_best_solution(result['best_solution'], kapasitas_kontainer, barang)
                best_fig.savefig(f"outputs/ga_pop{default_population_size}_iter{max_iter}_best.png")
                plt.close()
            
            run_results.append(result)
        
        results['population_size_fixed'][max_iter] = run_results
    
    default_max_iterations = max_iterations_list[0]  
    
    print("\nEksperimen 2: Fixed Max Iterations, Varying Population Size")
    print(f"Max Iterations: {default_max_iterations}")
    
    for pop_size in population_sizes:
        print(f"\nRunning with Population Size = {pop_size}")
        run_results = []
        
        for run in range(num_runs):
            print(f"  Run {run+1}/{num_runs}...")
            result = genetic_algorithm(
                kapasitas_kontainer=kapasitas_kontainer,
                barang=barang,
                population_size=pop_size,
                max_iterations=default_max_iterations,
                mutation_rate=mutation_rates[0], 
                obj_function=obj_function
            )
            
            if run == 0: 
                best_fig = visualize_best_solution(result['best_solution'], kapasitas_kontainer, barang)
                best_fig.savefig(f"outputs/ga_pop{pop_size}_iter{default_max_iterations}_best.png")
                plt.close()
            
            run_results.append(result)

        results['max_iterations_fixed'][pop_size] = run_results
    
    print("\n=== Eksperimen 3: Comparing Mutation Rates ===")
    print(f"Population Size: {default_population_size}, Max Iterations: {default_max_iterations}")
    
    for mutation_rate in mutation_rates:
        print(f"\nRunning with Mutation Rate = {mutation_rate}")
        run_results = []
        
        for run in range(num_runs):
            print(f"  Run {run+1}/{num_runs}...")
            result = genetic_algorithm(
                kapasitas_kontainer=kapasitas_kontainer,
                barang=barang,
                population_size=default_population_size,
                max_iterations=default_max_iterations,
                mutation_rate=mutation_rate,
                obj_function=obj_function
            )
            
            if run == 0:  
                best_fig = visualize_best_solution(result['best_solution'], kapasitas_kontainer, barang)
                best_fig.savefig(f"outputs/ga_mutrate{mutation_rate}_best.png")
                plt.close()
            
            run_results.append(result)
        results['mutation_rate_comparison'][mutation_rate] = run_results
    
    print("\n" + "="*80)
    print("HASIL PERBANDINGAN EKSPERIMEN (RATA-RATA DARI SEMUA RUN)")
    print("="*80 + "\n")
    
    print("--- Eksperimen 1: Varying Max Iterations (Fixed Pop Size) ---")
    print("Max Iter      | Avg Containers    | Avg Obj Value    | Avg Duration (s)")
    print("-"*80)
    for max_iter in max_iterations_list:
        runs = results['population_size_fixed'][max_iter]
        avg_container = sum(run['num_containers'] for run in runs) / len(runs)
        avg_obj = sum(run['best_fitness'] for run in runs) / len(runs)
        avg_duration = sum(run['duration'] for run in runs) / len(runs)
        print(f"{max_iter:<14} | {avg_container:<17.2f} | {avg_obj:<16.4f} | {avg_duration:<16.4f}")
    
    print("\n--- Eksperimen 2: Varying Population Size (Fixed Max Iter) ---")
    print("Pop Size      | Avg Containers    | Avg Obj Value    | Avg Duration (s)")
    print("-"*80)
    for pop_size in population_sizes:
        runs = results['max_iterations_fixed'][pop_size]
        avg_container = sum(run['num_containers'] for run in runs) / len(runs)
        avg_obj = sum(run['best_fitness'] for run in runs) / len(runs)
        avg_duration = sum(run['duration'] for run in runs) / len(runs)
        print(f"{pop_size:<14} | {avg_container:<17.2f} | {avg_obj:<16.4f} | {avg_duration:<16.4f}")
    
    print("\n--- Eksperimen 3: Varying Mutation Rates ---")
    print("Mut Rate      | Avg Containers    | Avg Obj Value    | Avg Duration (s)")
    print("-"*80)
    for mutation_rate in mutation_rates:
        runs = results['mutation_rate_comparison'][mutation_rate]
        avg_container = sum(run['num_containers'] for run in runs) / len(runs)
        avg_obj = sum(run['best_fitness'] for run in runs) / len(runs)
        avg_duration = sum(run['duration'] for run in runs) / len(runs)
        print(f"{mutation_rate:<14} | {avg_container:<17.2f} | {avg_obj:<16.4f} | {avg_duration:<16.4f}")
    
    print("\n" + "="*80)
    best_run = results['population_size_fixed'][max_iterations_list[-1]][0] 
    print("\n--- Best Solution (Example Run) ---")
    
    return results, best_run