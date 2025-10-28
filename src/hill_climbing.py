import copy
import time
from objective_function import calculate_objective

def move_item(state, source_idx, item_id, dest_idx):
    new_state = copy.deepcopy(state)
    new_state[source_idx].remove(item_id)
    if not new_state[source_idx]:
        new_state.pop(source_idx)
        if dest_idx > source_idx:
            dest_idx -= 1
    if dest_idx < len(new_state):
        new_state[dest_idx].append(item_id)
    else:
        new_state.append([item_id])
    return new_state

def swap_items(state, c1_idx, item1_id, c2_idx, item2_id):
    new_state = copy.deepcopy(state)
    new_state[c1_idx].remove(item1_id)
    new_state[c2_idx].remove(item2_id)
    new_state[c1_idx].append(item2_id)
    new_state[c2_idx].append(item1_id)
    return new_state

def generate_all_neighbors(current_state, capacity, sizes):
    all_neighbors = []
    for source_idx in range(len(current_state)):
        items_in_source = list(current_state[source_idx]) 
        for item_id in items_in_source:
            for dest_idx in range(len(current_state)):
            # Move 1: Memindahkan ke kontainer yang sudah ada
                if source_idx != dest_idx:
                    neighbor_state = move_item(current_state, source_idx, item_id, dest_idx)
                    heu_score = calculate_objective(neighbor_state, sizes, capacity)
                    all_neighbors.append((neighbor_state, heu_score))
            # Move 2: Menambahkan ke kontainer baru
            dest_idx_new = len(current_state)
            neighbor_state = move_item(current_state, source_idx, item_id, dest_idx_new)
            heu_score = calculate_objective(neighbor_state, sizes, capacity)
            all_neighbors.append((neighbor_state, heu_score))
    if len(current_state) >= 2:
        # Move 3: Menukar item antar dua kontainer
        for c1_idx in range(len(current_state)):
            for c2_idx in range(c1_idx + 1, len(current_state)):
                for item1_id in current_state[c1_idx]:
                    for item2_id in current_state[c2_idx]:
                        neighbor_state = swap_items(current_state, c1_idx, item1_id, c2_idx, item2_id)
                        heu_score = calculate_objective(neighbor_state, sizes, capacity)
                        all_neighbors.append((neighbor_state, heu_score))
    return all_neighbors

def steepest_ascent_hc(sizes, initial_state, capacity):
    current_state = copy.deepcopy(initial_state)
    current_heu = calculate_objective(initial_state, sizes, capacity)
    print(current_heu)
    success_objectives_history = [current_heu]
    objectives_history = [current_heu]
    iteration_count = 0
    start_time = time.process_time()
    print(f"[{iteration_count}] State Awal. Skor: {current_heu}")
    while True:
        iteration_count += 1
        all_neighbors = generate_all_neighbors(current_state, capacity, sizes)
        best_neighbor_state = None
        best_neighbor_heu = current_heu
        found_better_neighbor = False
        for neighbor_state, heu_score in all_neighbors:
            objectives_history.append(heu_score)
            if heu_score < best_neighbor_heu:
                best_neighbor_heu = heu_score
                best_neighbor_state = neighbor_state
                found_better_neighbor = True
        if found_better_neighbor:
            current_state = copy.deepcopy(best_neighbor_state)
            current_heu = best_neighbor_heu
            success_objectives_history.append(current_heu)
            print(f"[{iteration_count}] Pindah. Skor Baru: {current_heu}")
        else:
            break
    end_time = time.process_time()
    duration = end_time - start_time
    print(f"Total Iterasi: {iteration_count}")
    print(f"Durasi Pencarian: {duration:.4f} detik")
    return current_state, objectives_history, success_objectives_history