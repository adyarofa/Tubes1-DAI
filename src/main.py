import json
from first_fit import first_fit
from objective_function import calculate_objective
from genetic_algorithm import genetic_algorithm
from visualize import visualize, plot_objectives, plot_ga_convergence, plot_ga_convergence_line

with open("kontainer.json") as file:
    obj = json.load(file)
capacity = int(obj["kapasitas_kontainer"])
sizes = {item["id"]: item["ukuran"] for item in obj["barang"]}

print("="*80)
print("GENETIC ALGORITHM - BIN PACKING PROBLEM")
print("="*80)

state = first_fit(capacity, sizes)
print("\nFirst Fit Initial Solution:")
print(state)
print(f"Objective: {calculate_objective(state, sizes, capacity)}")

population_sizes = [20, 50, 100]  
max_iterations_list = [50, 100, 200]  
mutation_rates = [0.01, 0.2]
num_runs = 3  

results = {
    'population_fixed': {},
    'iteration_fixed': {},   
    'mutation_comparison': {} 
}

print("\n" + "="*80)
print("EKSPERIMEN 1: Fixed Population Size, Varying Max Iterations")
print("="*80)
fixed_population = population_sizes[1] 
print(f"Fixed Population Size: {fixed_population}")
print(f"Fixed Mutation Rate: {mutation_rates[0]}")

for max_iter in max_iterations_list:
    print(f"\n{'='*60}")
    print(f"Max Iterations: {max_iter}")
    print(f"{'='*60}")
    
    run_results = []
    
    for run in range(num_runs):
        print(f"\n--- Run {run+1}/{num_runs} ---")
        
        state = first_fit(capacity, sizes)
        
        print("Initial State:")
        print(state)
        initial_obj = calculate_objective(state, sizes, capacity)
        print(f"Initial Objective: {initial_obj:.4f}")
        
        best_state, objectives, success_objectives, avg_objectives, worst_objectives = genetic_algorithm(
            sizes, state, capacity,
            population_size=fixed_population,
            max_iterations=max_iter,
            mutation_rate=mutation_rates[0]
        )
        
        print("\nBest State:")
        print(best_state)
        final_obj = calculate_objective(best_state, sizes, capacity)
        print(f"Final Objective: {final_obj:.4f}")
        
        run_results.append({
            'initial_state': state,
            'final_state': best_state,
            'initial_obj': initial_obj,
            'final_obj': final_obj,
            'num_containers': len(best_state),
            'objectives': objectives,
            'success_objectives': success_objectives,
            'avg_objectives': avg_objectives,
            'worst_objectives': worst_objectives
        })
        
        if run == 0:
            visualize(state, sizes, capacity, 
                     f"Initial Packing (Pop={fixed_population}, Iter={max_iter})")
            visualize(best_state, sizes, capacity, 
                     f"Best Packing (Pop={fixed_population}, Iter={max_iter})")
            
            plot_ga_convergence(success_objectives, avg_objectives, worst_objectives,
                              f"GA Convergence - Scatter (Pop={fixed_population}, Iter={max_iter})")
            
            plot_ga_convergence_line(success_objectives, avg_objectives, worst_objectives,
                                    f"GA Convergence - Line (Pop={fixed_population}, Iter={max_iter})")
    
    results['population_fixed'][max_iter] = run_results

print("\n" + "="*80)
print("EKSPERIMEN 2: Fixed Max Iterations, Varying Population Size")
print("="*80)
fixed_iterations = max_iterations_list[1]  # 100
print(f"Fixed Max Iterations: {fixed_iterations}")
print(f"Fixed Mutation Rate: {mutation_rates[0]}")

for pop_size in population_sizes:
    print(f"\n{'='*60}")
    print(f"Population Size: {pop_size}")
    print(f"{'='*60}")
    
    run_results = []
    
    for run in range(num_runs):
        print(f"\n--- Run {run+1}/{num_runs} ---")
        
        state = first_fit(capacity, sizes)
        
        print("Initial State:")
        print(state)
        initial_obj = calculate_objective(state, sizes, capacity)
        print(f"Initial Objective: {initial_obj:.4f}")
        
        best_state, objectives, success_objectives, avg_objectives, worst_objectives = genetic_algorithm(
            sizes, state, capacity,
            population_size=pop_size,
            max_iterations=fixed_iterations,
            mutation_rate=mutation_rates[0]
        )
        
        print("\nBest State:")
        print(best_state)
        final_obj = calculate_objective(best_state, sizes, capacity)
        print(f"Final Objective: {final_obj:.4f}")
        
        run_results.append({
            'initial_state': state,
            'final_state': best_state,
            'initial_obj': initial_obj,
            'final_obj': final_obj,
            'num_containers': len(best_state),
            'objectives': objectives,
            'success_objectives': success_objectives,
            'avg_objectives': avg_objectives,
            'worst_objectives': worst_objectives
        })
        
        if run == 0:
            visualize(state, sizes, capacity, 
                     f"Initial Packing (Pop={pop_size}, Iter={fixed_iterations})")
            visualize(best_state, sizes, capacity, 
                     f"Best Packing (Pop={pop_size}, Iter={fixed_iterations})")
            
            plot_ga_convergence(success_objectives, avg_objectives, worst_objectives,
                              f"GA Convergence - Scatter (Pop={pop_size}, Iter={fixed_iterations})")
            
            plot_ga_convergence_line(success_objectives, avg_objectives, worst_objectives,
                                    f"GA Convergence - Line (Pop={pop_size}, Iter={fixed_iterations})")
    
    results['iteration_fixed'][pop_size] = run_results

print("\n" + "="*80)
print("EKSPERIMEN 3: Pengaruh Mutation Rate")
print("="*80)
print(f"Fixed Population Size: {fixed_population}")
print(f"Fixed Max Iterations: {fixed_iterations}")

for mut_rate in mutation_rates:
    print(f"\n{'='*60}")
    print(f"Mutation Rate: {mut_rate}")
    print(f"{'='*60}")
    
    run_results = []
    
    for run in range(num_runs):
        print(f"\n--- Run {run+1}/{num_runs} ---")
        
        state = first_fit(capacity, sizes)
        
        print("Initial State:")
        print(state)
        initial_obj = calculate_objective(state, sizes, capacity)
        print(f"Initial Objective: {initial_obj:.4f}")
        
        best_state, objectives, success_objectives, avg_objectives, worst_objectives = genetic_algorithm(
            sizes, state, capacity,
            population_size=fixed_population,
            max_iterations=fixed_iterations,
            mutation_rate=mut_rate
        )
        
        print("\nBest State:")
        print(best_state)
        final_obj = calculate_objective(best_state, sizes, capacity)
        print(f"Final Objective: {final_obj:.4f}")
        
        run_results.append({
            'initial_state': state,
            'final_state': best_state,
            'initial_obj': initial_obj,
            'final_obj': final_obj,
            'num_containers': len(best_state),
            'objectives': objectives,
            'success_objectives': success_objectives,
            'avg_objectives': avg_objectives,
            'worst_objectives': worst_objectives
        })
        
        if run == 0:
            visualize(state, sizes, capacity, 
                     f"Initial Packing (MutRate={mut_rate})")
            visualize(best_state, sizes, capacity, 
                     f"Best Packing (MutRate={mut_rate})")
            
            plot_ga_convergence(success_objectives, avg_objectives, worst_objectives,
                              f"GA Convergence - Scatter (MutRate={mut_rate})")
            
            plot_ga_convergence_line(success_objectives, avg_objectives, worst_objectives,
                                    f"GA Convergence - Line (MutRate={mut_rate})")
    
    results['mutation_comparison'][mut_rate] = run_results

print("\n" + "="*80)
print("SUMMARY HASIL EKSPERIMEN")
print("="*80)

print("\n--- EKSPERIMEN 1: Fixed Population, Varying Iterations ---")
print(f"{'Max Iter':<12} | {'Avg Containers':<15} | {'Avg Obj Value':<15}")
print("-"*47)
for max_iter in max_iterations_list:
    runs = results['population_fixed'][max_iter]
    avg_containers = sum(r['num_containers'] for r in runs) / len(runs)
    avg_obj = sum(r['final_obj'] for r in runs) / len(runs)
    std_obj = (sum((r['final_obj'] - avg_obj)**2 for r in runs) / len(runs))**0.5
    print(f"{max_iter:<12} | {avg_containers:<15.2f} | {avg_obj:<15.4f}")

print("\n--- EKSPERIMEN 2: Fixed Iterations, Varying Population ---")
print(f"{'Pop Size':<12} | {'Avg Containers':<15} | {'Avg Obj Value':<15}")
print("-"*47)
for pop_size in population_sizes:
    runs = results['iteration_fixed'][pop_size]
    avg_containers = sum(r['num_containers'] for r in runs) / len(runs)
    avg_obj = sum(r['final_obj'] for r in runs) / len(runs)
    std_obj = (sum((r['final_obj'] - avg_obj)**2 for r in runs) / len(runs))**0.5
    print(f"{pop_size:<12} | {avg_containers:<15.2f} | {avg_obj:<15.4f}")

print("\n--- EKSPERIMEN 3: Pengaruh Mutation Rate ---")
print(f"{'Mut Rate':<12} | {'Avg Containers':<15} | {'Avg Obj Value':<15}")
print("-"*47)
for mut_rate in mutation_rates:
    runs = results['mutation_comparison'][mut_rate]
    avg_containers = sum(r['num_containers'] for r in runs) / len(runs)
    avg_obj = sum(r['final_obj'] for r in runs) / len(runs)
    std_obj = (sum((r['final_obj'] - avg_obj)**2 for r in runs) / len(runs))**0.5
    print(f"{mut_rate:<12} | {avg_containers:<15.2f} | {avg_obj:<15.4f}")

print("\n" + "="*80)
print("EKSPERIMEN SELESAI")
print("="*80)