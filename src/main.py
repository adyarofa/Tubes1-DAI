import json
from first_fit import *
from objective_function import *
from hill_climbing import *
from visualize import *

# Load data dari JSON file, diubah jadi format yang sesuai
with open("kontainer.json") as file:
    obj = json.load(file)
capacity = int(obj["kapasitas_kontainer"])
sizes = {item["id"]: item["ukuran"] for item in obj["barang"]}

# Melakukan inisialisasi dengan first fit
state = first_fit(capacity, sizes)
print(state)