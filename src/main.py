import json
from first_fit import first_fit
from objective_function import obj_function
from hill_climbing import steepest_ascent_hc
from visualize import visualize, plot_objectives

# Load data dari JSON file, diubah jadi format yang sesuai
with open("kontainer.json") as file:
    obj = json.load(file)
kapasitas = int(obj["kapasitas_kontainer"])
barang = [(item["id"], item["ukuran"]) for item in obj["barang"]]
barang_dict = {item["id"]: item["ukuran"] for item in obj["barang"]}

# Melakukan inisialisasi dengan first fit
count_kontainer, kontainer, kapasitas_kontainer = first_fit(kapasitas, barang)
print(kontainer)
print(kapasitas_kontainer)
print(obj_function(kapasitas, count_kontainer, kapasitas_kontainer))

for i in range(3):
    print("Initial State:")
    print(kontainer)
    print(obj_function(kapasitas, count_kontainer, kapasitas_kontainer))
    visualize(kontainer, barang_dict, kapasitas, f"Initial Packing Run {i+1}")
    kontainer, objectives, success_objectives = steepest_ascent_hc(barang_dict, kontainer, kapasitas)
    print("Best State:")
    print(kontainer)
    print(obj_function(kapasitas, count_kontainer, kapasitas_kontainer))
    visualize(kontainer, barang_dict, kapasitas, f"Best Packing Run {i+1}")
    plot_objectives(objectives, f"Objective Function over All Successors in Run {i+1}", "Successors")
    plot_objectives(success_objectives, f"Best Objective Function over Iterations Run {i+1}", "Iterations")
