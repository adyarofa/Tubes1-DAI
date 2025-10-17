import copy
import time
from objective_function import obj_function 
import matplotlib.pyplot as plt

def get_item_size(barang_list, item_id):
    for item in barang_list:
        if item[0] == item_id:
            return item[1]
    return 0

def move_item(state, kapasitas_terisi, barang_list, source_idx, item_id, dest_idx):
    new_state = copy.deepcopy(state)
    new_kapasitas = copy.deepcopy(kapasitas_terisi)
    item_size = get_item_size(barang_list, item_id)
    
    # 1. Hapus dari kontainer sumber
    new_state[source_idx].remove(item_id)
    new_kapasitas[source_idx] -= item_size
    
    # 2. Hapus kontainer sumber jika kosong
    if not new_state[source_idx]:
        new_state.pop(source_idx)
        new_kapasitas.pop(source_idx)
        
        # Perlu penyesuaian dest_idx jika kontainer sumber ada sebelum kontainer tujuan
        if dest_idx > source_idx:
            dest_idx -= 1

    # 3. Pindahkan ke kontainer tujuan (jika dest_idx valid)
    if dest_idx < len(new_state):
        # Pindahkan ke kontainer yang sudah ada
        new_state[dest_idx].append(item_id)
        new_kapasitas[dest_idx] += item_size
    else:
        # Pindahkan ke kontainer baru (dest_idx == len(new_state))
        new_state.append([item_id])
        new_kapasitas.append(item_size)
        
    return new_state, new_kapasitas

def swap_items(state, kapasitas_terisi, barang_list, c1_idx, item1_id, c2_idx, item2_id):
    new_state = copy.deepcopy(state)
    new_kapasitas = copy.deepcopy(kapasitas_terisi)
    
    item1_size = get_item_size(barang_list, item1_id)
    item2_size = get_item_size(barang_list, item2_id)
    
    # 1. Hapus kedua item
    new_state[c1_idx].remove(item1_id)
    new_state[c2_idx].remove(item2_id)
    
    # 2. Tukar dan masukkan item
    new_state[c1_idx].append(item2_id)
    new_state[c2_idx].append(item1_id)
    
    # 3. Hitung ulang kapasitas kontainer
    new_kapasitas[c1_idx] = new_kapasitas[c1_idx] - item1_size + item2_size
    new_kapasitas[c2_idx] = new_kapasitas[c2_idx] - item2_size + item1_size
    
    return new_state, new_kapasitas

def generate_all_neighbors(current_state, current_kapasitas, kapasitas_maks, barang_list):
    all_neighbors = []
    
    # 1. MOVE TIPE 1: Memindahkan satu barang
    for source_idx in range(len(current_state)):
        # Membuat list item_id yang aman untuk diiterasi
        items_in_source = list(current_state[source_idx]) 
        for item_id in items_in_source:
            # Coba pindahkan ke kontainer yang sudah ada
            for dest_idx in range(len(current_state)):
                if source_idx != dest_idx:
                    neighbor_state, neighbor_kapasitas = move_item(current_state, current_kapasitas, barang_list, source_idx, item_id, dest_idx)
                    heu_score = obj_function(kapasitas_maks, len(neighbor_state), neighbor_kapasitas)
                    all_neighbors.append((neighbor_state, neighbor_kapasitas, heu_score))
            # Coba pindahkan ke kontainer baru (dest_idx = len(current_state))
            dest_idx_new = len(current_state)
            neighbor_state, neighbor_kapasitas = move_item(current_state, current_kapasitas, barang_list, source_idx, item_id, dest_idx_new)
            heu_score = obj_function(kapasitas_maks, len(neighbor_state), neighbor_kapasitas)
            all_neighbors.append((neighbor_state, neighbor_kapasitas, heu_score))

    # 2. MOVE TIPE 2: Menukar dua barang
    if len(current_state) >= 2:
        for c1_idx in range(len(current_state)):
            for c2_idx in range(c1_idx + 1, len(current_state)): # Hanya iterasi pasangan unik
                
                # Mengiterasi semua kombinasi item antar kedua kontainer
                for item1_id in current_state[c1_idx]:
                    for item2_id in current_state[c2_idx]:
                        neighbor_state, neighbor_kapasitas = swap_items(current_state, current_kapasitas, barang_list, c1_idx, item1_id, c2_idx, item2_id)
                        heu_score = obj_function(kapasitas_maks, len(neighbor_state), neighbor_kapasitas)
                        all_neighbors.append((neighbor_state, neighbor_kapasitas, heu_score))       
    return all_neighbors



def steepest_ascent_hc(barang, initial_state, kapasitas_maks, kapasitas_state):
    
    # Inisialisasi State Awal
    current_state = copy.deepcopy(initial_state)
    current_kapasitas = copy.deepcopy(kapasitas_state)
    current_heu = obj_function(kapasitas_maks, len(current_state), current_kapasitas)
    
    # Data Eksperimen
    success_objectives_history = [current_heu]
    objectives_history = [current_heu]
    iteration_count = 0
    start_time = time.process_time()

    print(f"[{iteration_count}] State Awal. Skor: {current_heu}")

    while True:
        iteration_count += 1
        all_neighbors = generate_all_neighbors(current_state, current_kapasitas, kapasitas_maks, barang)
        
        # Inisialisasi untuk mencari yang terbaik (Steepest)
        best_neighbor_state = None
        best_neighbor_kapasitas = None
        best_neighbor_heu = current_heu # Awalnya, yang terbaik adalah state saat ini
        found_better_neighbor = False
        
        # Iterasi semua neighbor yang dihasilkan untuk mencari yang paling optimal
        for neighbor_state, neighbor_kapasitas, heu_score in all_neighbors:
            objectives_history.append(heu_score)

            # Karena tujuan adalah MINIMASI, skor yang lebih kecil berarti lebih baik/steepest
            if heu_score < best_neighbor_heu:
                best_neighbor_heu = heu_score
                best_neighbor_state = neighbor_state
                best_neighbor_kapasitas = neighbor_kapasitas
                found_better_neighbor = True
            
            # Opsi: Jika skor sama (Sideways Move) - Abaikan untuk SAHC murni
            # elif heu_score == best_neighbor_heu and not found_better_neighbor:
            #    # Pilih acak dari yang terbaik (termasuk sideways)
            #    ... 

        # --- LANGKAH 3: AMBIL LANGKAH (THE MOVE) ---
        
        if found_better_neighbor:
            # Pindah ke state terbaik yang ditemukan (Steepest Ascent)
            current_state = copy.deepcopy(best_neighbor_state)
            current_kapasitas = copy.deepcopy(best_neighbor_kapasitas)
            current_heu = best_neighbor_heu
            success_objectives_history.append(current_heu)
            print(f"[{iteration_count}] Pindah. Skor Baru: {current_heu}")
        else:
            # Tidak ada neighbor yang lebih baik. Berhenti di local optima.
            break

    end_time = time.process_time()
    duration = end_time - start_time
    
    print(f"Total Iterasi: {iteration_count}")
    print(f"Durasi Pencarian: {duration:.4f} detik")
    
    return current_state, objectives_history, success_objectives_history