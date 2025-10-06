import json

# Load data dari JSON file, diubah jadi format yang sesuai (kapasitas jadi int, barang jadi list of tuples)
with open("kontainer.json") as file:
    obj = json.load(file)
kapasitas = int(obj["kapasitas_kontainer"])
barang = [(item["id"], item["ukuran"], False) for item in obj["barang"]]

