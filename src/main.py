import json
from first_fit import *
from objective_function import *
from genetic_algorithm import *
from visualize import *
from simulated_annealing import *
from hill_climbing import *

def run_simulated_annealing(state, sizes, capacity):
    for run in range(3):
        # Initial state
        print("Initial State:")
        print_output(state, sizes, capacity)
        visualize_pack(state, sizes, capacity, f"Initial Packing Run {run+1}")

        # Run SA
        best_state, best_obj, objectives, probabilities, stuck_count, duration = simulated_annealing(state, sizes, capacity)

        print("\nBest State:")
        print_output(best_state, sizes, capacity)
        visualize_pack(best_state, sizes, capacity, f"Best Packing Run {run+1}")

        print(f"Best Objective: {best_obj}")
        print(f"Durasi: {duration:.2f} detik")
        print(f"Frekuensi Stuck: {stuck_count}")

        # Plot objective vs iterasi
        plot_any(objectives, f"Objective Function over Iterations Run {run+1}", "Iteration", "Objective Value")

        # Plot e^(deltaE/T) vs iterasi
        plot_any(probabilities, f"e^(deltaE/T) over Iterations Run {run+1}", "Iteration", "Probability")


def run_genetic_algorithm(state, sizes, capacity):
    population_sizes = [20, 50, 100]  
    max_iterations_list = [50, 100, 200]  
    mutation_rates = [0.01, 0.2]
    num_runs = 3  
    results = {
        'population_fixed': {},
        'iteration_fixed': {},   
        'mutation_comparison': {} 
    }
    print("EKSPERIMEN 1: Fixed Population Size, Varying Max Iterations")
    fixed_population = population_sizes[1] 
    print(f"Fixed Population Size: {fixed_population}")
    print(f"Fixed Mutation Rate: {mutation_rates[0]}")

    for max_iter in max_iterations_list:
        print(f"Max Iterations: {max_iter}")
        run_results = []
        for run in range(num_runs):
            print(f"\n--- Run {run+1}/{num_runs} ---")
            print("Initial State:")
            print_output(state, sizes, capacity)
            initial_obj = calculate_objective(state, sizes, capacity)
            print(f"Initial Objective: {initial_obj:.4f}")
            best_state, objectives, success_objectives, avg_objectives, worst_objectives = genetic_algorithm(sizes, state, capacity, population_size=fixed_population, max_iterations=max_iter, mutation_rate=mutation_rates[0])
            print("\nBest State:")
            print_output(best_state, sizes, capacity)
            state = best_state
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
                visualize_pack(state, sizes, capacity, f"Initial Packing (Pop={fixed_population}, Iter={max_iter})")
                visualize_pack(best_state, sizes, capacity, f"Best Packing (Pop={fixed_population}, Iter={max_iter})")
                plot_any(objectives, "Objective Function over Generations", "Generation", "Objective Value")
                plot_ga_convergence(success_objectives, avg_objectives, worst_objectives, f"GA Convergence - Scatter (Pop={fixed_population}, Iter={max_iter})")
                plot_ga_convergence_line(success_objectives, avg_objectives, worst_objectives, f"GA Convergence - Line (Pop={fixed_population}, Iter={max_iter})")
        results['population_fixed'][max_iter] = run_results

    print("EKSPERIMEN 2: Fixed Max Iterations, Varying Population Size")
    fixed_iterations = max_iterations_list[1]  # 100
    print(f"Fixed Max Iterations: {fixed_iterations}")
    print(f"Fixed Mutation Rate: {mutation_rates[0]}")

    for pop_size in population_sizes:
        print(f"Population Size: {pop_size}")
        run_results = []
        for run in range(num_runs):
            print(f"\n--- Run {run+1}/{num_runs} ---")
            state = first_fit(capacity, sizes)
            print("Initial State:")
            print_output(state, sizes, capacity)
            initial_obj = calculate_objective(state, sizes, capacity)
            print(f"Initial Objective: {initial_obj:.4f}")
            best_state, objectives, success_objectives, avg_objectives, worst_objectives = genetic_algorithm(sizes, state, capacity, population_size=pop_size, max_iterations=fixed_iterations, mutation_rate=mutation_rates[0])
            print("\nBest State:")
            print_output(best_state, sizes, capacity)
            state = best_state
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
                visualize_pack(state, sizes, capacity, f"Initial Packing (Pop={pop_size}, Iter={fixed_iterations})")
                visualize_pack(best_state, sizes, capacity, f"Best Packing (Pop={pop_size}, Iter={fixed_iterations})")
                plot_any(objectives, "Objective Function over Generations", "Generation", "Objective Value")
                plot_ga_convergence(success_objectives, avg_objectives, worst_objectives, f"GA Convergence - Scatter (Pop={pop_size}, Iter={fixed_iterations})")
                plot_ga_convergence_line(success_objectives, avg_objectives, worst_objectives, f"GA Convergence - Line (Pop={pop_size}, Iter={fixed_iterations})")
        results['iteration_fixed'][pop_size] = run_results

    print("EKSPERIMEN 3: Pengaruh Mutation Rate")
    print(f"Fixed Population Size: {fixed_population}")
    print(f"Fixed Max Iterations: {fixed_iterations}")

    for mut_rate in mutation_rates:
        print(f"Mutation Rate: {mut_rate}")
        run_results = []
        for run in range(num_runs):
            print(f"\n--- Run {run+1}/{num_runs} ---")
            print("Initial State:")
            print_output(state, sizes, capacity)
            initial_obj = calculate_objective(state, sizes, capacity)
            print(f"Initial Objective: {initial_obj:.4f}")
            best_state, objectives, success_objectives, avg_objectives, worst_objectives = genetic_algorithm( sizes, state, capacity, population_size=fixed_population, max_iterations=fixed_iterations, mutation_rate=mut_rate)
            print("\nBest State:")
            print_output(best_state, sizes, capacity)
            state = best_state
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
                visualize_pack(state, sizes, capacity, f"Initial Packing (MutRate={mut_rate})")
                visualize_pack(best_state, sizes, capacity, f"Best Packing (MutRate={mut_rate})")
                plot_any(objectives, "Objective Function over Generations", "Generation", "Objective Value")
                plot_ga_convergence(success_objectives, avg_objectives, worst_objectives, f"GA Convergence - Scatter (MutRate={mut_rate})")
                plot_ga_convergence_line(success_objectives, avg_objectives, worst_objectives, f"GA Convergence - Line (MutRate={mut_rate})")
        results['mutation_comparison'][mut_rate] = run_results

    print("SUMMARY HASIL EKSPERIMEN")

    print("\n--- EKSPERIMEN 1: Fixed Population, Varying Iterations ---")
    print(f"{'Max Iter':<12} | {'Avg Containers':<15} | {'Avg Obj Value':<15}")
    print("-"*47)
    for max_iter in max_iterations_list:
        runs = results['population_fixed'][max_iter]
        avg_containers = sum(r['num_containers'] for r in runs) / len(runs)
        avg_obj = sum(r['final_obj'] for r in runs) / len(runs)
        print(f"{max_iter:<12} | {avg_containers:<15.2f} | {avg_obj:<15.4f}")

    print("\n--- EKSPERIMEN 2: Fixed Iterations, Varying Population ---")
    print(f"{'Pop Size':<12} | {'Avg Containers':<15} | {'Avg Obj Value':<15}")
    print("-"*47)
    for pop_size in population_sizes:
        runs = results['iteration_fixed'][pop_size]
        avg_containers = sum(r['num_containers'] for r in runs) / len(runs)
        avg_obj = sum(r['final_obj'] for r in runs) / len(runs)
        print(f"{pop_size:<12} | {avg_containers:<15.2f} | {avg_obj:<15.4f}")

    print("\n--- EKSPERIMEN 3: Pengaruh Mutation Rate ---")
    print(f"{'Mut Rate':<12} | {'Avg Containers':<15} | {'Avg Obj Value':<15}")
    print("-"*47)
    for mut_rate in mutation_rates:
        runs = results['mutation_comparison'][mut_rate]
        avg_containers = sum(r['num_containers'] for r in runs) / len(runs)
        avg_obj = sum(r['final_obj'] for r in runs) / len(runs)
        print(f"{mut_rate:<12} | {avg_containers:<15.2f} | {avg_obj:<15.4f}")

def run_steepest_ascent_hill_climbing(state, sizes, capacity):
    for i in range(3):
        print("Initial State:")
        print_output(state, sizes, capacity)
        visualize_pack(state, sizes, capacity, f"Initial Packing Run {i+1}")
        state, objectives, success_objectives, iteration_count, duration = steepest_ascent_hc(sizes, state, capacity)
        print("Best State:")
        print_output(state, sizes, capacity)
        visualize_pack(state, sizes, capacity, f"Best Packing Run {i+1}")
        print(f"Best Objective: {calculate_objective(state, sizes, capacity)}")
        print(f"Durasi: {duration:.2f} detik")
        print(f"Total Iterasi: {iteration_count}")
        plot_any(objectives, f"Objective Function over All Successors in Run {i+1}", "Successors", "Objective Value")
        if(len(success_objectives)>1):
            plot_any(success_objectives, f"Best Objective Function over Iterations Run {i+1}", "Iterations", "Objective Value")

def run_stochastic_hill_climbing(state, sizes, capacity):
    for i in range(3):
        print("Initial State:")
        print_output(state, sizes, capacity)
        visualize_pack(state, sizes, capacity, f"Initial Packing Run {i+1}")
        state, objectives, success_objectives, iteration_count, duration = stochastic_hc(sizes, state, capacity)
        print("Best State:")
        print_output(state, sizes, capacity)
        visualize_pack(state, sizes, capacity, f"Best Packing Run {i+1}")
        print(f"Best Objective: {calculate_objective(state, sizes, capacity)}")
        print(f"Durasi: {duration:.2f} detik")
        print(f"Total Iterasi: {iteration_count}")
        plot_any(objectives, f"Objective Function over All Successors in Run {i+1}", "Successors", "Objective Value")
        if(len(success_objectives)>1):
            plot_any(success_objectives, f"Best Objective Function over Iterations Run {i+1}", "Iterations", "Objective Value")

def run_sideways_move_hill_climbing(state, sizes, capacity):
    for i in range(3):
        print("Initial State:")
        print_output(state, sizes, capacity)
        visualize_pack(state, sizes, capacity, f"Initial Packing Run {i+1}")
        state, objectives, success_objectives, iteration_count, duration = sideways_move_hc(sizes, state, capacity)
        print("Best State:")
        print_output(state, sizes, capacity)
        visualize_pack(state, sizes, capacity, f"Best Packing Run {i+1}")
        print(f"Best Objective: {calculate_objective(state, sizes, capacity)}")
        print(f"Durasi: {duration:.2f} detik")
        print(f"Total Iterasi: {iteration_count}")
        plot_any(objectives, f"Objective Function over All Successors in Run {i+1}", "Successors", "Objective Value")
        if(len(success_objectives)>1):
            plot_any(success_objectives, f"Best Objective Function over Iterations Run {i+1}", "Iterations", "Objective Value")

def run_random_restart_hill_climbing(state, sizes, capacity):
    for i in range(3):
        print("Initial State:")
        print_output(state, sizes, capacity)
        visualize_pack(state, sizes, capacity, f"Initial Packing Run {i+1}")
        state, objectives, success_objectives, iteration_count, duration = random_restart_hc(sizes, state, capacity)
        print("Best State:")
        print_output(state, sizes, capacity)
        visualize_pack(state, sizes, capacity, f"Best Packing Run {i+1}")
        print(f"Best Objective: {calculate_objective(state, sizes, capacity)}")
        print(f"Durasi: {duration:.2f} detik")
        print(f"Total Iterasi: {iteration_count}")
        plot_any(objectives, f"Objective Function over All Successors in Run {i+1}", "Successors", "Objective Value")
        if(len(success_objectives)>1):
            plot_any(success_objectives, f"Best Objective Function over Iterations Run {i+1}", "Iterations", "Objective Value")

# Load data dari JSON file, diubah jadi format yang sesuai
with open("kontainer.json") as file:
    obj = json.load(file)
capacity = int(obj["kapasitas_kontainer"])
sizes = {item["id"]: item["ukuran"] for item in obj["barang"]}

state = first_fit(capacity, sizes)
print("\nFirst Fit Initial Solution:")
print_output(state, sizes, capacity)
print(f"Objective: {calculate_objective(state, sizes, capacity)}")

while True:
    print("\nPilih algoritma yang ingin dijalankan:")
    print("1. Simulated Annealing")
    print("2. Genetic Algorithm")
    print("3. Steepest Ascent Hill Climbing")
    print("4. Stochastic Hill Climbing")
    print("5. Sideways Move Hill Climbing")
    print("6. Random Restart Hill Climbing")
    print("0. Keluar")
    choice = input("Masukkan pilihan (0-6): ")
    if choice == '1':
        print("Menjalankan Simulated Annealing...")
        run_simulated_annealing(state, sizes, capacity)
    elif choice == '2':
        print("Mennjalankan Genetic Algorithm...")
        run_genetic_algorithm(state, sizes, capacity)
    elif choice == '3':
        print("Menjalankan Steepest Ascent Hill Climbing...")
        run_steepest_ascent_hill_climbing(state, sizes, capacity)
    elif choice == '4':
        print("Menjalankan Stochastic Hill Climbing...")
        run_stochastic_hill_climbing(state, sizes, capacity)
    elif choice == '5':
        print("Menjalankan Sideways Move Hill Climbing...")
        run_sideways_move_hill_climbing(state, sizes, capacity)
    elif choice == '6':
        print("Menjalankan Random Restart Hill Climbing...")
        run_random_restart_hill_climbing(state, sizes, capacity)
    elif choice == '0':
        print("Keluar dari program.")
        break
    else:
        print("Pilihan tidak valid. Silakan coba lagi.")
