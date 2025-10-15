import json
from first_fit import first_fit
from objective_function import obj_function

# Load data dari JSON file, diubah jadi format yang sesuai (kapasitas jadi int, barang jadi list of tuples)
with open("kontainer.json") as file:
    obj = json.load(file)
kapasitas = int(obj["kapasitas_kontainer"])
barang = [(item["id"], item["ukuran"]) for item in obj["barang"]]

# Melakukan inisialisasi dengan first fit
count_kontainer, kontainer, kapasitas_kontainer = first_fit(kapasitas, barang)
print(kontainer)
print(kapasitas_kontainer)
print(obj_function(kapasitas, count_kontainer, kapasitas_kontainer))