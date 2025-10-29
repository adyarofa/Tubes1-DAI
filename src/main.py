import json
from first_fit import first_fit
from objective_function import calculate_objective
from hill_climbing import steepest_ascent_hc, stochastic_hc, sideways_move_hc, random_restart_hc
from visualize import visualize, plot_objectives

# Load data dari JSON file, diubah jadi format yang sesuai
with open("kontainer.json") as file:
    obj = json.load(file)
capacity = int(obj["kapasitas_kontainer"])
sizes = {item["id"]: item["ukuran"] for item in obj["barang"]}

# Melakukan inisialisasi dengan first fit
state = first_fit(capacity, sizes)
print(state)

for i in range(3):
    print("Initial State:")
    print(state)
    print(calculate_objective(state, sizes, capacity))
    visualize(state, sizes, capacity, f"Initial Packing Run {i+1}")
    state, objectives, success_objectives = random_restart_hc(sizes, state, capacity)
    print("Best State:")
    print(state)
    print(calculate_objective(state, sizes, capacity))
    visualize(state, sizes, capacity, f"Best Packing Run {i+1}")
    plot_objectives(objectives, f"Objective Function over All Successors in Run {i+1}", "Successors")
    if(len(success_objectives)>1):
        plot_objectives(success_objectives, f"Best Objective Function over Iterations Run {i+1}", "Iterations")
