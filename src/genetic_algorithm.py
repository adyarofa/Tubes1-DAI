import random
import copy
import time
import json
import numpy as np
import matplotlib.pyplot as plt

from first_fit import first_fit
from objective_function import obj_function

class GeneticAlgorithm:
    def __init__(self, kapasitas, barang, population_size=50, max_iterations=100, 
                 mutation_rate=0.4, crossover_rate=0.8, elitism_count=1):

        self.kapasitas = kapasitas
        self.barang = barang
        self.barang_dict = {item[0]: item[1] for item in barang}
        self.population_size = population_size
        self.max_iterations = max_iterations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elitism_count = elitism_count
        
        self.best_fitness_history = []
        self.avg_fitness_history = []
        self.best_solution = None
        self.best_fitness = float('inf')
        self.initial_population = None
        
    def create_individual(self):
        shuffled_barang = copy.deepcopy(self.barang)
        
        if random.random() < 0.5:
            random.shuffle(shuffled_barang)
        else:
            strategy = random.choice(['desc', 'asc', 'random_chunk'])
            if strategy == 'desc':
                shuffled_barang.sort(key=lambda x: x[1], reverse=True)
            elif strategy == 'asc':
                shuffled_barang.sort(key=lambda x: x[1])
            else:
                random.shuffle(shuffled_barang)
        
        count_kontainer, kontainer, kapasitas_kontainer = first_fit(
            self.kapasitas, shuffled_barang
        )
        
        return {
            'kontainer': kontainer,
            'kapasitas_kontainer': kapasitas_kontainer,
            'count_kontainer': count_kontainer
        }
    
    def initialize_population(self):
        population = []

        num_worst = max(10, int(self.population_size * 0.4))
        for _ in range(num_worst):
            kontainer = [[item[0]] for item in self.barang]
            kapasitas_kontainer = [item[1] for item in self.barang]
            population.append({
                'kontainer': kontainer,
                'kapasitas_kontainer': kapasitas_kontainer,
                'count_kontainer': len(self.barang)
            })
        
        num_bad = max(8, int(self.population_size * 0.3))
        for _ in range(num_bad):
            sorted_barang = sorted(self.barang, key=lambda x: x[1])
            if random.random() < 0.5:
                random.shuffle(sorted_barang)
            count_kontainer, kontainer, kapasitas_kontainer = first_fit(
                self.kapasitas, sorted_barang
            )
            population.append({
                'kontainer': kontainer,
                'kapasitas_kontainer': kapasitas_kontainer,
                'count_kontainer': count_kontainer
            })
        
        num_medium = max(5, int(self.population_size * 0.2))
        for _ in range(num_medium):
            shuffled = copy.deepcopy(self.barang)
            random.shuffle(shuffled)
            count_kontainer, kontainer, kapasitas_kontainer = first_fit(
                self.kapasitas, shuffled
            )
            population.append({
                'kontainer': kontainer,
                'kapasitas_kontainer': kapasitas_kontainer,
                'count_kontainer': count_kontainer
            })
        

        while len(population) < self.population_size:
            sorted_barang = sorted(self.barang, key=lambda x: x[1], reverse=True)
            count_kontainer, kontainer, kapasitas_kontainer = first_fit(
                self.kapasitas, sorted_barang
            )
            population.append({
                'kontainer': kontainer,
                'kapasitas_kontainer': kapasitas_kontainer,
                'count_kontainer': count_kontainer
            })
        
        self.initial_population = copy.deepcopy(population)
        return population
    
    def calculate_fitness(self, individual):
        return obj_function(
            self.kapasitas,
            individual['count_kontainer'],
            individual['kapasitas_kontainer']
        )
    
    def selection_tournament(self, population, fitnesses, tournament_size=3):
        tournament_indices = random.sample(range(len(population)), tournament_size)
        tournament_fitnesses = [fitnesses[i] for i in tournament_indices]
        winner_index = tournament_indices[tournament_fitnesses.index(min(tournament_fitnesses))]
        return copy.deepcopy(population[winner_index])
    
    def crossover_order(self, parent1, parent2):
        if random.random() > self.crossover_rate:
            return copy.deepcopy(parent1)
        
        all_items_p1 = []
        for kontainer in parent1['kontainer']:
            all_items_p1.extend(kontainer)
        
        all_items_p2 = []
        for kontainer in parent2['kontainer']:
            all_items_p2.extend(kontainer)
        
        crossover_point = random.randint(1, len(all_items_p1) - 1)
        child_items = all_items_p1[:crossover_point]
        
        for item in all_items_p2:
            if item not in child_items:
                child_items.append(item)
        
        child_items_with_size = [(item, self.barang_dict[item]) for item in child_items]
        count_kontainer, kontainer, kapasitas_kontainer = first_fit(
            self.kapasitas, child_items_with_size
        )
        
        return {
            'kontainer': kontainer,
            'kapasitas_kontainer': kapasitas_kontainer,
            'count_kontainer': count_kontainer
        }
    
    def mutate_swap(self, individual):
        if random.random() > self.mutation_rate:
            return individual
        
        individual = copy.deepcopy(individual)
        
        if individual['count_kontainer'] < 2:
            return individual
        
        container_indices = random.sample(range(individual['count_kontainer']), 2)
        container1_idx, container2_idx = container_indices
        
        if (len(individual['kontainer'][container1_idx]) == 0 or 
            len(individual['kontainer'][container2_idx]) == 0):
            return individual
        
        item1_idx = random.randint(0, len(individual['kontainer'][container1_idx]) - 1)
        item2_idx = random.randint(0, len(individual['kontainer'][container2_idx]) - 1)
        
        item1 = individual['kontainer'][container1_idx][item1_idx]
        item2 = individual['kontainer'][container2_idx][item2_idx]
        
        size1 = self.barang_dict[item1]
        size2 = self.barang_dict[item2]
        
        individual['kontainer'][container1_idx][item1_idx] = item2
        individual['kontainer'][container2_idx][item2_idx] = item1
        individual['kapasitas_kontainer'][container1_idx] += (size2 - size1)
        individual['kapasitas_kontainer'][container2_idx] += (size1 - size2)
        
        return individual
    
    def mutate_move(self, individual):
        if random.random() > self.mutation_rate:
            return individual
        
        individual = copy.deepcopy(individual)
        
        if individual['count_kontainer'] < 1:
            return individual
        
        source_idx = random.randint(0, individual['count_kontainer'] - 1)
        
        if len(individual['kontainer'][source_idx]) == 0:
            return individual
        
        item_idx = random.randint(0, len(individual['kontainer'][source_idx]) - 1)
        item = individual['kontainer'][source_idx][item_idx]
        size = self.barang_dict[item]
        
        if random.random() < 0.3:
            individual['kontainer'].append([item])
            individual['kapasitas_kontainer'].append(size)
            individual['count_kontainer'] += 1
            
            individual['kontainer'][source_idx].pop(item_idx)
            individual['kapasitas_kontainer'][source_idx] -= size
            
            if len(individual['kontainer'][source_idx]) == 0:
                individual['kontainer'].pop(source_idx)
                individual['kapasitas_kontainer'].pop(source_idx)
                individual['count_kontainer'] -= 1
        else:
            target_idx = random.randint(0, individual['count_kontainer'] - 1)
            
            if target_idx != source_idx:
                individual['kontainer'][target_idx].append(item)
                individual['kapasitas_kontainer'][target_idx] += size
                
                individual['kontainer'][source_idx].pop(item_idx)
                individual['kapasitas_kontainer'][source_idx] -= size
                
                if len(individual['kontainer'][source_idx]) == 0:
                    individual['kontainer'].pop(source_idx)
                    individual['kapasitas_kontainer'].pop(source_idx)
                    individual['count_kontainer'] -= 1
        
        return individual
    
    def mutate(self, individual):
        if random.random() < 0.5:
            individual = self.mutate_swap(individual)
        if random.random() < 0.5:
            individual = self.mutate_move(individual)
        return individual
    
    def run(self):
        start_time = time.time()
        
        population = self.initialize_population()
        
        for generation in range(self.max_iterations):
            fitnesses = [self.calculate_fitness(ind) for ind in population]
            
            best_gen_fitness = min(fitnesses)
            avg_gen_fitness = sum(fitnesses) / len(fitnesses)
            
            self.best_fitness_history.append(best_gen_fitness)
            self.avg_fitness_history.append(avg_gen_fitness)
            
            best_idx = fitnesses.index(best_gen_fitness)
            if best_gen_fitness < self.best_fitness:
                self.best_fitness = best_gen_fitness
                self.best_solution = copy.deepcopy(population[best_idx])
            
            new_population = []
            
            sorted_indices = sorted(range(len(fitnesses)), key=lambda i: fitnesses[i])
            for i in range(self.elitism_count):
                new_population.append(copy.deepcopy(population[sorted_indices[i]]))
            
            while len(new_population) < self.population_size:
                parent1 = self.selection_tournament(population, fitnesses)
                parent2 = self.selection_tournament(population, fitnesses)
                child = self.crossover_order(parent1, parent2)
                child = self.mutate(child)
                new_population.append(child)
            
            population = new_population
        
        end_time = time.time()
        duration = end_time - start_time
        
        return {
            'best_solution': self.best_solution,
            'best_fitness': self.best_fitness,
            'initial_population': self.initial_population,
            'final_population': population,
            'best_fitness_history': self.best_fitness_history,
            'avg_fitness_history': self.avg_fitness_history,
            'duration': duration,
            'iterations': self.max_iterations,
            'population_size': self.population_size,
            'mutation_rate': self.mutation_rate
        }

def visualize_solution(solution, kapasitas, barang_dict, title="Best Packing"):
    n_containers = solution['count_kontainer']
    
    fig, axes = plt.subplots(1, n_containers, figsize=(4*n_containers, 6))
    
    if n_containers == 1:
        axes = [axes]
    
    fig.suptitle(title, fontsize=16, fontweight='bold', y=0.98)
    
    colors = plt.cm.tab20(np.linspace(0, 1, 20))
    
    for idx in range(n_containers):
        ax = axes[idx]
        kontainer = solution['kontainer'][idx]
        total_cap = solution['kapasitas_kontainer'][idx]
        
        bottom = 0
        for item_idx, item_id in enumerate(kontainer):
            item_size = barang_dict[item_id]
            color = colors[item_idx % len(colors)]
            
            ax.bar(0, item_size, bottom=bottom, color=color, 
                  edgecolor='black', linewidth=1.5, width=0.6)
            ax.text(0, bottom + item_size/2, item_id,
                   ha='center', va='center', fontsize=11, fontweight='bold')
            
            bottom += item_size
        
        ax.axhline(y=kapasitas, color='red', linestyle='--', linewidth=2)
        ax.set_ylim(0, max(kapasitas * 1.1, total_cap * 1.05))
        ax.set_xlim(-0.5, 0.5)
        ax.set_xticks([])
        ax.set_title(f'Bin {idx+1}\nTotal: {total_cap}', 
                    fontsize=12, fontweight='bold', pad=10)
        
        if idx == 0:
            ax.set_ylabel('Ukuran', fontsize=11, fontweight='bold')
        else:
            ax.set_yticks([])
    
    plt.tight_layout()
    return fig


def visualize_comparison(initial_solution, final_solution, kapasitas, barang_dict,
                         initial_fitness, final_fitness):
    n_init = initial_solution['count_kontainer']
    n_final = final_solution['count_kontainer']
    max_bins = max(n_init, n_final)
    
    fig = plt.figure(figsize=(4*max_bins, 10))
    colors = plt.cm.tab20(np.linspace(0, 1, 20))
    
    for idx in range(n_init):
        ax = plt.subplot(2, max_bins, idx + 1)
        kontainer = initial_solution['kontainer'][idx]
        total_cap = initial_solution['kapasitas_kontainer'][idx]
        
        bottom = 0
        for item_idx, item_id in enumerate(kontainer):
            item_size = barang_dict[item_id]
            color = colors[item_idx % len(colors)]
            
            ax.bar(0, item_size, bottom=bottom, color=color, 
                  edgecolor='black', linewidth=1.5, width=0.6)
            ax.text(0, bottom + item_size/2, item_id,
                   ha='center', va='center', fontsize=10, fontweight='bold')
            bottom += item_size
        
        ax.axhline(y=kapasitas, color='red', linestyle='--', linewidth=2)
        ax.set_ylim(0, max(kapasitas * 1.1, total_cap * 1.05))
        ax.set_xlim(-0.5, 0.5)
        ax.set_xticks([])
        ax.set_title(f'Bin {idx+1}\nTotal: {total_cap}', fontsize=11, fontweight='bold')
        
        if idx == 0:
            ax.set_ylabel('Solusi Awal\n\nUkuran', fontsize=11, fontweight='bold')
        else:
            ax.set_yticks([])
    
    for idx in range(n_final):
        ax = plt.subplot(2, max_bins, max_bins + idx + 1)
        kontainer = final_solution['kontainer'][idx]
        total_cap = final_solution['kapasitas_kontainer'][idx]
        
        bottom = 0
        for item_idx, item_id in enumerate(kontainer):
            item_size = barang_dict[item_id]
            color = colors[item_idx % len(colors)]
            
            ax.bar(0, item_size, bottom=bottom, color=color, 
                  edgecolor='black', linewidth=1.5, width=0.6)
            ax.text(0, bottom + item_size/2, item_id,
                   ha='center', va='center', fontsize=10, fontweight='bold')
            bottom += item_size
        
        ax.axhline(y=kapasitas, color='red', linestyle='--', linewidth=2)
        ax.set_ylim(0, max(kapasitas * 1.1, total_cap * 1.05))
        ax.set_xlim(-0.5, 0.5)
        ax.set_xticks([])
        ax.set_title(f'Bin {idx+1}\nTotal: {total_cap}', fontsize=11, fontweight='bold')
        
        if idx == 0:
            ax.set_ylabel('Solusi Akhir\n\nUkuran', fontsize=11, fontweight='bold')
        else:
            ax.set_yticks([])
    
    fig.suptitle(f'Perbandingan Solusi\nAwal (Fitness: {initial_fitness:.2f}) vs Akhir (Fitness: {final_fitness:.2f})',
                fontsize=14, fontweight='bold', y=0.995)
    
    plt.tight_layout()
    return fig


def plot_fitness_evolution(best_history, avg_history, title="Fitness Evolution"):
    fig, ax = plt.subplots(figsize=(10, 6))
    
    iterations = range(len(best_history))
    
    ax.plot(iterations, best_history, 'b-', linewidth=2, label='Best Fitness', 
            marker='o', markersize=3)
    ax.plot(iterations, avg_history, 'r--', linewidth=2, label='Average Fitness', 
            marker='s', markersize=3)
    
    ax.set_xlabel('Iterasi/Generasi', fontsize=12, fontweight='bold')
    ax.set_ylabel('Fitness Value', fontsize=12, fontweight='bold')
    ax.set_title(title, fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    return fig


def plot_comparison_experiments(results_list, param_name, param_values):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 5))
    
    colors = ['red', 'blue', 'green', 'orange', 'purple']
    
    for i, (results, param_val) in enumerate(zip(results_list, param_values)):
        for j, result in enumerate(results):
            alpha = 0.3 if j > 0 else 1.0
            ax1.plot(result['best_fitness_history'], 
                    color=colors[i % len(colors)], alpha=alpha,
                    label=f'{param_name}={param_val}' if j == 0 else '')
    
    ax1.set_xlabel('Iterasi', fontweight='bold')
    ax1.set_ylabel('Best Fitness', fontweight='bold')
    ax1.set_title(f'Best Fitness vs Iterasi', fontweight='bold')
    ax1.legend()
    ax1.grid(True, alpha=0.3)
    
    for i, (results, param_val) in enumerate(zip(results_list, param_values)):
        for j, result in enumerate(results):
            alpha = 0.3 if j > 0 else 1.0
            ax2.plot(result['avg_fitness_history'], 
                    color=colors[i % len(colors)], alpha=alpha,
                    label=f'{param_name}={param_val}' if j == 0 else '')
    
    ax2.set_xlabel('Iterasi', fontweight='bold')
    ax2.set_ylabel('Average Fitness', fontweight='bold')
    ax2.set_title(f'Average Fitness vs Iterasi', fontweight='bold')
    ax2.legend()
    ax2.grid(True, alpha=0.3)
    
    plt.tight_layout()
    return fig

def print_solution(solution, kapasitas, fitness, title="Solution"):
    """Cetak solusi dalam format yang rapi"""
    print(f"\n{'='*70}")
    print(f"{title}")
    print(f"{'='*70}")
    print(f"Total Kontainer Digunakan: {solution['count_kontainer']}")
    print(f"Nilai Objective Function: {fitness:.4f}")
    print()
    
    for i, kontainer in enumerate(solution['kontainer']):
        total_size = solution['kapasitas_kontainer'][i]
        status = "✓" if total_size <= kapasitas else "✗ OVERLOAD"
        print(f"{i+1}. Kontainer {i+1} (Total: {total_size}/{kapasitas}) {status}")
        for item in kontainer:
            print(f"   - {item}")
    print(f"{'='*70}\n")

def run_experiment(kapasitas, barang, population_size, max_iterations, 
                   mutation_rate, num_runs=3):
    results = []
    
    for run in range(num_runs):
        print(f"  Run {run + 1}/{num_runs}...", end=" ")
        
        ga = GeneticAlgorithm(
            kapasitas=kapasitas,
            barang=barang,
            population_size=population_size,
            max_iterations=max_iterations,
            mutation_rate=mutation_rate
        )
        
        result = ga.run()
        results.append(result)
        print(f"Best Fitness: {result['best_fitness']:.2f}, Durasi: {result['duration']:.3f}s")
    
    return results


def experiment_vary_iterations(kapasitas, barang):
    print("\n" + "="*80)
    print("EKSPERIMEN 1: Variasi Iterasi (Populasi=50, Mutation=0.4)")
    print("="*80)
    
    iteration_values = [50, 100, 200]
    all_results = []
    
    for iterations in iteration_values:
        print(f"\n--- Iterasi = {iterations} ---")
        results = run_experiment(kapasitas, barang, 50, iterations, 0.4)
        all_results.append(results)
        
        avg_fitness = np.mean([r['best_fitness'] for r in results])
        std_fitness = np.std([r['best_fitness'] for r in results])
        avg_duration = np.mean([r['duration'] for r in results])
        print(f"  Rata-rata Best Fitness: {avg_fitness:.2f} ± {std_fitness:.2f}")
        print(f"  Rata-rata Durasi: {avg_duration:.3f}s")
    
    fig = plot_comparison_experiments(all_results, "Iterasi", iteration_values)
    plt.savefig('ga_experiment_iterations.png', dpi=300, bbox_inches='tight')
    print("\n✓ Saved: ga_experiment_iterations.png")
    
    return all_results


def experiment_vary_population(kapasitas, barang):
    print("\n" + "="*80)
    print("EKSPERIMEN 2: Variasi Populasi (Iterasi=100, Mutation=0.4)")
    print("="*80)
    
    population_values = [30, 50, 100]
    all_results = []
    
    for population in population_values:
        print(f"\n--- Populasi = {population} ---")
        results = run_experiment(kapasitas, barang, population, 100, 0.4)
        all_results.append(results)
        
        avg_fitness = np.mean([r['best_fitness'] for r in results])
        std_fitness = np.std([r['best_fitness'] for r in results])
        avg_duration = np.mean([r['duration'] for r in results])
        print(f"  Rata-rata Best Fitness: {avg_fitness:.2f} ± {std_fitness:.2f}")
        print(f"  Rata-rata Durasi: {avg_duration:.3f}s")
    
    fig = plot_comparison_experiments(all_results, "Populasi", population_values)
    plt.savefig('ga_experiment_population.png', dpi=300, bbox_inches='tight')
    print("\n✓ Saved: ga_experiment_population.png")
    
    return all_results


def experiment_vary_mutation(kapasitas, barang):
    print("\n" + "="*80)
    print("EKSPERIMEN 3: Variasi Mutation Rate (Populasi=50, Iterasi=100)")
    print("="*80)
    
    mutation_values = [0.3, 0.5]
    all_results = []
    
    for mutation in mutation_values:
        print(f"\n--- Mutation Rate = {mutation} ---")
        results = run_experiment(kapasitas, barang, 50, 100, mutation)
        all_results.append(results)
        
        avg_fitness = np.mean([r['best_fitness'] for r in results])
        std_fitness = np.std([r['best_fitness'] for r in results])
        avg_duration = np.mean([r['duration'] for r in results])
        print(f"  Rata-rata Best Fitness: {avg_fitness:.2f} ± {std_fitness:.2f}")
        print(f"  Rata-rata Durasi: {avg_duration:.3f}s")
    
    fig = plot_comparison_experiments(all_results, "Mutation", mutation_values)
    plt.savefig('ga_experiment_mutation.png', dpi=300, bbox_inches='tight')
    print("\n✓ Saved: ga_experiment_mutation.png")
    
    return all_results

def main():
    print("="*80)
    print("GENETIC ALGORITHM - BIN PACKING PROBLEM")
    print("="*80)
    
    with open("kontainer.json") as file:
        data = json.load(file)
    
    kapasitas = int(data["kapasitas_kontainer"])
    barang = [(item["id"], item["ukuran"]) for item in data["barang"]]
    
    print(f"\nData Input:")
    print(f"  Kapasitas Kontainer: {kapasitas}")
    print(f"  Jumlah Barang: {len(barang)}")
    print(f"  Total Ukuran: {sum(item[1] for item in barang)}")
    print(f"  Minimum Teoritis: {sum(item[1] for item in barang) / kapasitas:.1f} kontainer")
    
    print("\n" + "="*80)
    print("DEMO SEDERHANA (1 Run)")
    print("="*80)
    
    ga = GeneticAlgorithm(
        kapasitas=kapasitas,
        barang=barang,
        population_size=50,
        max_iterations=100,
        mutation_rate=0.4
    )
    
    result = ga.run()
    
    initial_fitnesses = [ga.calculate_fitness(ind) for ind in result['initial_population']]
    
    sorted_indices = sorted(range(len(initial_fitnesses)), 
                           key=lambda i: initial_fitnesses[i], reverse=True)
    
    percentile_idx = sorted_indices[min(len(sorted_indices) // 5, len(sorted_indices) - 1)]
    initial_solution = result['initial_population'][percentile_idx]
    initial_fitness = initial_fitnesses[percentile_idx]
    
    print_solution(initial_solution, kapasitas, initial_fitness, "STATE AWAL")
    print_solution(result['best_solution'], kapasitas, result['best_fitness'], "STATE AKHIR")
    
    print(f"\n{'='*70}")
    print(f"Improvement: {initial_fitness - result['best_fitness']:.4f}")
    print(f"Jumlah Populasi: {result['population_size']}")
    print(f"Banyak Iterasi: {result['iterations']}")
    print(f"Mutation Rate: {result['mutation_rate']}")
    print(f"Durasi Pencarian: {result['duration']:.3f} detik")
    print(f"{'='*70}")
    
    fig1 = visualize_comparison(initial_solution, result['best_solution'], 
                                kapasitas, ga.barang_dict, initial_fitness, result['best_fitness'])
    plt.savefig('ga_demo_comparison.png', dpi=300, bbox_inches='tight')
    print("\n✓ Saved: ga_demo_comparison.png")
    
    fig2 = plot_fitness_evolution(result['best_fitness_history'], 
                                  result['avg_fitness_history'],
                                  "Evolusi Fitness (Demo)")
    plt.savefig('ga_demo_evolution.png', dpi=300, bbox_inches='tight')
    print("✓ Saved: ga_demo_evolution.png")
    
    print("\n" + "="*80)
    print("MEMULAI EKSPERIMEN LENGKAP (SESUAI SPESIFIKASI)")
    print("="*80)
    
    results_iter = experiment_vary_iterations(kapasitas, barang)
    results_pop = experiment_vary_population(kapasitas, barang)
    results_mut = experiment_vary_mutation(kapasitas, barang)
    
    plt.show()
    
    print("\n" + "="*80)
    print("Program selesai!")
    print("="*80)

if __name__ == "__main__":
    main()