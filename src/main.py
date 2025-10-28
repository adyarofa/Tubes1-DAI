import json
import os
import time
import matplotlib.pyplot as plt
from first_fit import first_fit
from objective_function import obj_function
from genetic_algorithm import run_experiment

os.makedirs("outputs", exist_ok=True)

with open("kontainer.json") as file:
    obj = json.load(file)
kapasitas = int(obj["kapasitas_kontainer"])
barang = [(item["id"], item["ukuran"]) for item in obj["barang"]]

print("="*60)
print("FIRST FIT ALGORITHM")
print("="*60)

start_time = time.time()
count_kontainer, kontainer, kapasitas_kontainer = first_fit(kapasitas, barang)
first_fit_obj_value = obj_function(kapasitas, count_kontainer, kapasitas_kontainer)
duration = time.time() - start_time

print(f"\nInitial state: Random ordering of items")
print(f"Final state: {count_kontainer} containers")
for i, container in enumerate(kontainer):
    print(f"Container {i+1}: {container} (Load: {kapasitas_kontainer[i]}/{kapasitas})")

print(f"\nObjective function value: {first_fit_obj_value:.4f}")
print(f"Duration: {duration:.4f} seconds")

print("\n" + "="*60)
print("GENETIC ALGORITHM EXPERIMENTS")
print("="*60)

population_sizes = [20, 50, 100]
max_iterations_list = [50, 100, 200]
mutation_rates = [0.01, 0.5]

results, best_run = run_experiment(
    kapasitas_kontainer=kapasitas,
    barang=barang,
    obj_function=obj_function,
    population_sizes=population_sizes,
    max_iterations_list=max_iterations_list,
    mutation_rates=mutation_rates,
    num_runs=3
)

print("\n" + "="*60)
print("GENERATING COMPARISON CHARTS")
print("="*60)

plt.figure(figsize=(12, 8))

plt.subplot(2, 2, 1)
avg_obj_values = []
for max_iter in max_iterations_list:
    runs = results['population_size_fixed'][max_iter]
    avg_obj = sum(run['best_fitness'] for run in runs) / len(runs)
    avg_obj_values.append(avg_obj)
plt.bar(range(len(max_iterations_list)), avg_obj_values)
plt.xticks(range(len(max_iterations_list)), max_iterations_list)
plt.xlabel('Max Iterations')
plt.ylabel('Avg Objective Value')
plt.title('Effect of Max Iterations on Objective Value')
plt.grid(True, axis='y')

plt.subplot(2, 2, 2)
avg_durations = []
for max_iter in max_iterations_list:
    runs = results['population_size_fixed'][max_iter]
    avg_duration = sum(run['duration'] for run in runs) / len(runs)
    avg_durations.append(avg_duration)
plt.bar(range(len(max_iterations_list)), avg_durations)
plt.xticks(range(len(max_iterations_list)), max_iterations_list)
plt.xlabel('Max Iterations')
plt.ylabel('Avg Duration (s)')
plt.title('Effect of Max Iterations on Duration')
plt.grid(True, axis='y')

plt.subplot(2, 2, 3)
avg_obj_values = []
for pop_size in population_sizes:
    runs = results['max_iterations_fixed'][pop_size]
    avg_obj = sum(run['best_fitness'] for run in runs) / len(runs)
    avg_obj_values.append(avg_obj)
plt.bar(range(len(population_sizes)), avg_obj_values)
plt.xticks(range(len(population_sizes)), population_sizes)
plt.xlabel('Population Size')
plt.ylabel('Avg Objective Value')
plt.title('Effect of Population Size on Objective Value')
plt.grid(True, axis='y')

plt.subplot(2, 2, 4)
avg_durations = []
for pop_size in population_sizes:
    runs = results['max_iterations_fixed'][pop_size]
    avg_duration = sum(run['duration'] for run in runs) / len(runs)
    avg_durations.append(avg_duration)
plt.bar(range(len(population_sizes)), avg_durations)
plt.xticks(range(len(population_sizes)), population_sizes)
plt.xlabel('Population Size')
plt.ylabel('Avg Duration (s)')
plt.title('Effect of Population Size on Duration')
plt.grid(True, axis='y')

plt.tight_layout()
plt.savefig('outputs/parameter_comparison.png')
plt.close()

plt.figure(figsize=(12, 5))

plt.subplot(1, 2, 1)
avg_obj_values = []
for mut_rate in mutation_rates:
    runs = results['mutation_rate_comparison'][mut_rate]
    avg_obj = sum(run['best_fitness'] for run in runs) / len(runs)
    avg_obj_values.append(avg_obj)
plt.bar(range(len(mutation_rates)), avg_obj_values)
plt.xticks(range(len(mutation_rates)), mutation_rates)
plt.xlabel('Mutation Rate')
plt.ylabel('Avg Objective Value')
plt.title('Effect of Mutation Rate on Objective Value')
plt.grid(True, axis='y')

plt.subplot(1, 2, 2)
avg_durations = []
for mut_rate in mutation_rates:
    runs = results['mutation_rate_comparison'][mut_rate]
    avg_duration = sum(run['duration'] for run in runs) / len(runs)
    avg_durations.append(avg_duration)
plt.bar(range(len(mutation_rates)), avg_durations)
plt.xticks(range(len(mutation_rates)), mutation_rates)
plt.xlabel('Mutation Rate')
plt.ylabel('Avg Duration (s)')
plt.title('Effect of Mutation Rate on Duration')
plt.grid(True, axis='y')

plt.tight_layout()
plt.savefig('outputs/mutation_rate_comparison.png')
plt.close()

plt.figure(figsize=(10, 6))
plt.plot(best_run['best_obj_history'], label='Best Objective Value')
plt.plot(best_run['avg_fitness_history'], label='Avg Objective Value')
plt.xlabel('Iteration')
plt.ylabel('Objective Value')
plt.title('Objective Function Value over Iterations (Best Run)')
plt.legend()
plt.grid(True)
plt.savefig('outputs/objective_value_over_iterations.png')
plt.close()

print("\n" + "="*60)
print("FINAL RESULTS SUMMARY")
print("="*60)

print("\n--- First Fit Algorithm ---")
print(f"Containers: {count_kontainer}")
print(f"Objective value: {first_fit_obj_value:.4f}")
print(f"Duration: {duration:.4f} seconds")

print("\n--- Genetic Algorithm (Best Run) ---")
print(f"Initial state: {len(best_run['initial_state'])} containers")
print(f"Final state: {len(best_run['best_solution'])} containers")

print("\nBest solution details:")
best_loads = []
for i, container in enumerate(best_run['best_solution']):
    container_load = sum(next(b[1] for b in barang if b[0] == item) for item in container)
    best_loads.append(container_load)
    print(f"Container {i+1} (Load: {container_load}/{kapasitas}):")
    sorted_items = sorted(container, key=lambda x: next(b[1] for b in barang if b[0] == x), reverse=True)
    for item in sorted_items:
        item_size = next(b[1] for b in barang if b[0] == item)
        print(f"  - {item} ({item_size})")

print(f"\nObjective value: {best_run['best_fitness']:.4f}")
print(f"Duration: {best_run['duration']:.4f} seconds")

print("\n--- Improvement ---")
improvement = (first_fit_obj_value - best_run['best_fitness']) / first_fit_obj_value * 100 if first_fit_obj_value != 0 else 0
print(f"Objective value improvement: {improvement:.2f}%")

print("\n" + "="*60)
print("EXPERIMENT RESULTS SUMMARY")
print("="*60)

print("\n--- Experiment 1: Fixed Population Size, Varying Max Iterations ---")
print("Max Iter      | Avg Containers    | Avg Obj Value    | Avg Duration (s)")
print("-"*80)
for max_iter in max_iterations_list:
    runs = results['population_size_fixed'][max_iter]
    avg_container = sum(run['num_containers'] for run in runs) / len(runs)
    avg_obj = sum(run['best_fitness'] for run in runs) / len(runs)
    avg_duration = sum(run['duration'] for run in runs) / len(runs)
    print(f"{max_iter:<14} | {avg_container:<17.2f} | {avg_obj:<16.4f} | {avg_duration:<16.4f}")

print("\n--- Experiment 2: Fixed Max Iterations, Varying Population Size ---")
print("Pop Size      | Avg Containers    | Avg Obj Value    | Avg Duration (s)")
print("-"*80)
for pop_size in population_sizes:
    runs = results['max_iterations_fixed'][pop_size]
    avg_container = sum(run['num_containers'] for run in runs) / len(runs)
    avg_obj = sum(run['best_fitness'] for run in runs) / len(runs)
    avg_duration = sum(run['duration'] for run in runs) / len(runs)
    print(f"{pop_size:<14} | {avg_container:<17.2f} | {avg_obj:<16.4f} | {avg_duration:<16.4f}")

print("\n--- Experiment 3: Effect of Mutation Rate ---")
print("Mut Rate      | Avg Containers    | Avg Obj Value    | Avg Duration (s)")
print("-"*80)
for mut_rate in mutation_rates:
    runs = results['mutation_rate_comparison'][mut_rate]
    avg_container = sum(run['num_containers'] for run in runs) / len(runs)
    avg_obj = sum(run['best_fitness'] for run in runs) / len(runs)
    avg_duration = sum(run['duration'] for run in runs) / len(runs)
    print(f"{mut_rate:<14} | {avg_container:<17.2f} | {avg_obj:<16.4f} | {avg_duration:<16.4f}")

print("\nAll results and visualizations have been saved to the 'outputs' directory.")