"""
Genetic Algorithm untuk Bin Packing Problem
Sesuai Spesifikasi Tugas Besar 1 IF3070
Jalankan: python genetic_algorithm.py
"""
import random
import copy
import time
import json
import numpy as np
import matplotlib.pyplot as plt

# Asumsikan file-file ini berada di direktori yang sama
from first_fit import first_fit
from objective_function import obj_function

# ============================================================================
# KELAS UTAMA GENETIC ALGORITHM
# ============================================================================

class GeneticAlgorithm:
    def __init__(self, kapasitas, barang, population_size=50, max_iterations=100,
                 mutation_rate=0.4, crossover_rate=0.8, elitism_count=2):
        self.kapasitas = kapasitas
        self.barang = barang
        self.barang_dict = {item[0]: item[1] for item in barang}
        self.population_size = population_size
        self.max_iterations = max_iterations
        self.mutation_rate = mutation_rate
        self.crossover_rate = crossover_rate
        self.elitism_count = elitism_count
        
        # Variabel untuk menyimpan hasil
        self.best_fitness_history = []
        self.avg_fitness_history = []
        self.best_solution = None
        self.best_fitness = float('inf')

    def _cleanup_solution(self, individual):
        """Helper function untuk membersihkan kontainer kosong dan update data."""
        # Hapus kontainer yang kosong (list kosong)
        individual['kontainer'] = [k for k in individual['kontainer'] if k]
        # Update jumlah kontainer
        individual['count_kontainer'] = len(individual['kontainer'])
        # Update kembali kapasitas terpakai
        individual['kapasitas_kontainer'] = [sum(self.barang_dict[item] for item in k) for k in individual['kontainer']]
        return individual

    def initialize_population(self):
        """
        Membuat populasi awal dengan keragaman yang sehat.
        Campuran dari solusi baik (FFD), buruk (FFA), dan acak.
        """
        population = []
        
        # Tentukan proporsi untuk setiap jenis solusi
        num_good = int(self.population_size * 0.2)  # 20% baik (First-Fit Decreasing)
        num_bad = int(self.population_size * 0.3)   # 30% buruk (First-Fit Ascending)
        # Sisanya 50% acak
        
        # 1. Buat individu 'baik'
        for _ in range(num_good):
            sorted_barang = sorted(self.barang, key=lambda x: x[1], reverse=True)
            _, kontainer, kapasitas_kontainer = first_fit(self.kapasitas, sorted_barang)
            population.append({
                'kontainer': kontainer, 'kapasitas_kontainer': kapasitas_kontainer, 'count_kontainer': len(kontainer)
            })
            
        # 2. Buat individu 'buruk'
        for _ in range(num_bad):
            sorted_barang = sorted(self.barang, key=lambda x: x[1])
            _, kontainer, kapasitas_kontainer = first_fit(self.kapasitas, sorted_barang)
            population.append({
                'kontainer': kontainer, 'kapasitas_kontainer': kapasitas_kontainer, 'count_kontainer': len(kontainer)
            })

        # 3. Isi sisanya dengan individu acak
        while len(population) < self.population_size:
            shuffled_barang = copy.deepcopy(self.barang)
            random.shuffle(shuffled_barang)
            _, kontainer, kapasitas_kontainer = first_fit(self.kapasitas, shuffled_barang)
            population.append({
                'kontainer': kontainer, 'kapasitas_kontainer': kapasitas_kontainer, 'count_kontainer': len(kontainer)
            })
            
        return population

    def calculate_fitness(self, individual):
        """Menghitung fitness (nilai objective function) dari individu."""
        return obj_function(
            self.kapasitas,
            individual['count_kontainer'],
            individual['kapasitas_kontainer']
        )

    def selection_tournament(self, population, fitnesses, tournament_size=3):
        """Seleksi parent menggunakan tournament."""
        tournament_indices = random.sample(range(len(population)), tournament_size)
        # Cari individu dengan fitness terendah (karena ini cost function)
        winner_index = min(tournament_indices, key=lambda i: fitnesses[i])
        return population[winner_index]

    def crossover(self, parent1, parent2):
        """
        Crossover: Menggabungkan urutan barang dari dua parent, lalu
        membuat solusi baru menggunakan First-Fit (decoder).
        """
        if random.random() > self.crossover_rate:
            return copy.deepcopy(parent1)

        # Ubah parent menjadi list urutan barang
        p1_items = [item for kontainer in parent1['kontainer'] for item in kontainer]
        p2_items = [item for kontainer in parent2['kontainer'] for item in kontainer]

        # Order Crossover (OX1)
        start, end = sorted(random.sample(range(len(p1_items)), 2))
        child_middle = p1_items[start:end]
        child_ends = [item for item in p2_items if item not in child_middle]
        
        child_items_flat = child_ends[:start] + child_middle + child_ends[start:]
        child_items_with_size = [(item, self.barang_dict[item]) for item in child_items_flat]

        # Decode: Buat solusi baru dari urutan barang hasil crossover
        _, kontainer, kapasitas_kontainer = first_fit(self.kapasitas, child_items_with_size)
        
        return {
            'kontainer': kontainer, 'kapasitas_kontainer': kapasitas_kontainer, 'count_kontainer': len(kontainer)
        }

    def mutate(self, individual):
        """
        Mutasi: Mengubah solusi secara acak untuk eksplorasi.
        Ada dua tipe: menukar barang antar kontainer, atau memindahkan barang.
        """
        if random.random() > self.mutation_rate:
            return individual

        mutated_ind = copy.deepcopy(individual)

        # Pilih tipe mutasi secara acak
        if random.random() < 0.5 and mutated_ind['count_kontainer'] >= 2:
            # Tipe 1: SWAP - Tukar barang antar 2 kontainer
            k1_idx, k2_idx = random.sample(range(mutated_ind['count_kontainer']), 2)
            if not mutated_ind['kontainer'][k1_idx] or not mutated_ind['kontainer'][k2_idx]:
                return mutated_ind
            
            item1_idx = random.randrange(len(mutated_ind['kontainer'][k1_idx]))
            item2_idx = random.randrange(len(mutated_ind['kontainer'][k2_idx]))
            
            item1 = mutated_ind['kontainer'][k1_idx][item1_idx]
            item2 = mutated_ind['kontainer'][k2_idx][item2_idx]
            
            mutated_ind['kontainer'][k1_idx][item1_idx], mutated_ind['kontainer'][k2_idx][item2_idx] = item2, item1
        
        else:
            # Tipe 2: MOVE - Pindahkan barang ke kontainer lain atau kontainer baru
            if mutated_ind['count_kontainer'] == 0 or not any(mutated_ind['kontainer']):
                 return mutated_ind
            
            source_idx = random.choice([i for i, k in enumerate(mutated_ind['kontainer']) if k])
            item_idx = random.randrange(len(mutated_ind['kontainer'][source_idx]))
            
            item = mutated_ind['kontainer'][source_idx].pop(item_idx)

            # 70% pindah ke kontainer yang ada, 30% buat kontainer baru
            if random.random() < 0.7 and mutated_ind['count_kontainer'] > 0:
                target_idx = random.randrange(mutated_ind['count_kontainer'])
                mutated_ind['kontainer'][target_idx].append(item)
            else:
                mutated_ind['kontainer'].append([item])
        
        # Selalu bersihkan dan update solusi setelah mutasi
        return self._cleanup_solution(mutated_ind)

    def run(self):
        """Menjalankan proses evolusi Genetic Algorithm."""
        start_time = time.time()
        
        population = self.initialize_population()
        self.initial_population = copy.deepcopy(population) # Simpan populasi awal
        
        for generation in range(self.max_iterations):
            fitnesses = [self.calculate_fitness(ind) for ind in population]
            
            # Catat fitness terbaik (minimum) dan rata-rata untuk plot
            best_gen_fitness = min(fitnesses)
            avg_gen_fitness = sum(fitnesses) / len(fitnesses)
            self.best_fitness_history.append(best_gen_fitness)
            self.avg_fitness_history.append(avg_gen_fitness)
            
            # Update solusi terbaik global jika ditemukan yang lebih baik
            if best_gen_fitness < self.best_fitness:
                self.best_fitness = best_gen_fitness
                best_idx = fitnesses.index(best_gen_fitness)
                self.best_solution = copy.deepcopy(population[best_idx])
            
            # Buat populasi baru untuk generasi berikutnya
            new_population = []
            
            # Elitism: Bawa individu terbaik langsung ke generasi berikutnya
            sorted_indices = sorted(range(len(fitnesses)), key=lambda i: fitnesses[i])
            for i in range(self.elitism_count):
                new_population.append(population[sorted_indices[i]])
            
            # Hasilkan sisa populasi dari Crossover dan Mutasi
            while len(new_population) < self.population_size:
                parent1 = self.selection_tournament(population, fitnesses)
                parent2 = self.selection_tournament(population, fitnesses)
                child = self.crossover(parent1, parent2)
                child = self.mutate(child)
                new_population.append(child)
            
            population = new_population
        
        duration = time.time() - start_time
        
        return {
            'best_solution': self.best_solution, 'best_fitness': self.best_fitness,
            'initial_population': self.initial_population, 'duration': duration,
            'best_fitness_history': self.best_fitness_history, 'avg_fitness_history': self.avg_fitness_history,
            'params': {'pop_size': self.population_size, 'iterations': self.max_iterations, 'mutation_rate': self.mutation_rate}
        }

# ============================================================================
# FUNGSI UNTUK EKSPERIMEN DAN VISUALISASI
# ============================================================================

def print_solution(solution, title="Solusi"):
    """Mencetak detail solusi dalam format yang mudah dibaca."""
    fitness = obj_function(100, solution['count_kontainer'], solution['kapasitas_kontainer'])
    print(f"\n--- {title} ---")
    print(f"Nilai Objective Function: {fitness:.4f}")
    print(f"Jumlah Kontainer: {solution['count_kontainer']}")
    for i, k in enumerate(solution['kontainer']):
        total_ukuran = sum(10 for item in k) # Placeholder, asumsi ukuran 10 jika tidak ada
        print(f"  - Kontainer {i+1} (Total: {solution['kapasitas_kontainer'][i]}): {k}")

def plot_fitness_evolution(history, title):
    """Membuat plot evolusi fitness (best vs average)."""
    plt.figure(figsize=(12, 6))
    plt.plot(history['best_fitness_history'], label='Best Fitness (Minimum)')
    plt.plot(history['avg_fitness_history'], label='Average Fitness')
    plt.title(title)
    plt.xlabel("Generasi")
    plt.ylabel("Nilai Objective Function (Cost)")
    plt.legend()
    plt.grid(True)
    return plt

def run_full_experiment(kapasitas, barang):
    """Menjalankan semua skenario eksperimen sesuai spesifikasi."""
    
    # --- FUNGSI HELPER UNTUK MENJALANKAN SATU SET EKSPERIMEN ---
    def execute_scenario(scenario_name, param_name, param_values, static_params):
        print(f"\n{'='*20} {scenario_name} {'='*20}")
        all_results = []
        for val in param_values:
            params = static_params.copy()
            params[param_name] = val
            print(f"\nMenjalankan untuk {param_name} = {val} (3 kali)...")
            run_results = []
            for i in range(3):
                ga = GeneticAlgorithm(kapasitas, barang, **params)
                result = ga.run()
                print(f"  Run {i+1}: Fitness={result['best_fitness']:.2f}, Durasi={result['duration']:.2f}s")
                run_results.append(result)
            all_results.append(run_results)
        return all_results
    
    # --- SKENARIO 1: Variasi Iterasi ---
    results_iter = execute_scenario(
        "SKENARIO 1: Variasi Iterasi", "max_iterations", [50, 100, 200],
        {'population_size': 50, 'mutation_rate': 0.4}
    )
    
    # --- SKENARIO 2: Variasi Populasi ---
    results_pop = execute_scenario(
        "SKENARIO 2: Variasi Populasi", "population_size", [30, 50, 100],
        {'max_iterations': 100, 'mutation_rate': 0.4}
    )
    
    # --- SKENARIO 3: Variasi Mutasi ---
    results_mut = execute_scenario(
        "SKENARIO 3: Variasi Mutasi", "mutation_rate", [0.2, 0.5],
        {'population_size': 50, 'max_iterations': 100}
    )
    
    # (Fungsi untuk membuat plot perbandingan bisa ditambahkan di sini jika perlu)
    print("\nSemua eksperimen selesai.")

# ============================================================================
# MAIN DRIVER
# ============================================================================

if __name__ == "__main__":
    with open("kontainer.json") as file:
        data = json.load(file)
    
    kapasitas = int(data["kapasitas_kontainer"])
    barang = [(item["id"], item["ukuran"]) for item in data["barang"]]

    # --- DEMO SEDERHANA (1 KALI RUN) ---
    print("="*60)
    print("MENJALANKAN DEMO SEDERHANA (1 RUN)")
    print("="*60)
    
    ga_demo = GeneticAlgorithm(kapasitas, barang, population_size=50, max_iterations=100)
    hasil_demo = ga_demo.run()

    # Cari solusi TERBAIK dan TERBURUK dari generasi awal untuk perbandingan
    initial_fitnesses = [ga_demo.calculate_fitness(ind) for ind in hasil_demo['initial_population']]
    best_initial_idx = np.argmin(initial_fitnesses)
    worst_initial_idx = np.argmax(initial_fitnesses)
    
    state_awal_terbaik = hasil_demo['initial_population'][best_initial_idx]
    state_awal_terburuk = hasil_demo['initial_population'][worst_initial_idx]
    
    # Tampilkan hasil
    print_solution(state_awal_terbaik, "STATE AWAL (Terbaik di Generasi 0)")
    print_solution(hasil_demo['best_solution'], "STATE AKHIR (Solusi Final)")
    
    print("\n--- RINGKASAN DEMO ---")
    print(f"Parameter: Populasi={hasil_demo['params']['pop_size']}, Iterasi={hasil_demo['params']['iterations']}, Mutasi={hasil_demo['params']['mutation_rate']:.2f}")
    print(f"Durasi Pencarian: {hasil_demo['duration']:.3f} detik")
    
    # Buat plot untuk demo
    plot = plot_fitness_evolution(hasil_demo, "Evolusi Fitness (Demo Run)")
    plot.savefig("demo_fitness_evolution.png")
    print("\nPlot evolusi fitness untuk demo disimpan sebagai 'demo_fitness_evolution.png'")
    
    # --- EKSPERIMEN LENGKAP ---
    run_full_experiment(kapasitas, barang)
    
    print("\nProgram selesai.")