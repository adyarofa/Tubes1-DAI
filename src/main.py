import json
from first_fit import *
from objective_function import *
from visualize import *
from simulated_annealing import *

# Load data dari JSON file, diubah jadi format yang sesuai
with open("kontainer.json") as file:
    obj = json.load(file)
capacity = int(obj["kapasitas_kontainer"])
sizes = {item["id"]: item["ukuran"] for item in obj["barang"]}

# Melakukan inisialisasi dengan first fit
state = first_fit(capacity, sizes)
print(state)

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
    print(f"Duration: {duration:.2f} seconds")
    print(f"Frekuensi Stuck: {stuck_count}")

    # Plot objective vs iterasi
    plot_any(objectives, f"Objective Function over Iterations Run {run+1}", "Iteration", "Objective Value")

    # Plot e^(deltaE/T) vs iterasi
    plot_any(probabilities, f"e^(deltaE/T) over Iterations Run {run+1}", "Iteration", "Probability")