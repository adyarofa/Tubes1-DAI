import copy
import random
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

# Fungsi neighbor acak untuk Stochastic Hill Climbing
def random_get_neighbor(state):
    new_state = copy.deepcopy(state)
    move_type = random.choice([1, 2])
    if move_type == 1: # Memindahkan item ke kontainer lain atau baru
        from_bin_idx = random.randint(0, len(new_state) - 1)
        if not new_state[from_bin_idx]:
            return new_state
        item = random.choice(new_state[from_bin_idx])
        new_state[from_bin_idx].remove(item)
        if random.random() < 0.5 or len(new_state) == 1:
            new_state.append([item])
        else:
            to_bin_idx = random.choice([i for i in range(len(new_state)) if i != from_bin_idx])
            new_state[to_bin_idx].append(item)
    else: # Menukar item antar dua kontainer
        if len(new_state) < 2:
            return new_state
        bin1_idx = random.randint(0, len(new_state) - 1)
        bin2_idx = random.choice([i for i in range(len(new_state)) if i != bin1_idx])
        if not new_state[bin1_idx] or not new_state[bin2_idx]:
            return new_state
        item1 = random.choice(new_state[bin1_idx])
        item2 = random.choice(new_state[bin2_idx])
        new_state[bin1_idx].remove(item1)
        new_state[bin2_idx].remove(item2)
        new_state[bin1_idx].append(item2)
        new_state[bin2_idx].append(item1)
    new_state = [bin for bin in new_state if bin]
    return new_state

def stochastic_hc(sizes, initial_state, capacity, max_repeats=100):
    current_state = copy.deepcopy(initial_state)
    current_heu = calculate_objective(initial_state, sizes, capacity)
    print(current_heu)
    success_objectives_history = [current_heu]
    objectives_history = [current_heu]
    iteration_count = 0
    start_time = time.process_time()
    best_neighbor_state = None
    best_neighbor_heu = current_heu
    print(f"[{iteration_count}] State Awal. Skor: {current_heu}")
    while iteration_count<max_repeats:
        iteration_count += 1
        random_neighbor_state = random_get_neighbor(current_state)
        heu_score = calculate_objective(random_neighbor_state, sizes, capacity)
        objectives_history.append(heu_score)
        if heu_score < best_neighbor_heu:
            best_neighbor_heu = heu_score
            best_neighbor_state = random_neighbor_state
            current_state = copy.deepcopy(best_neighbor_state)
            current_heu = best_neighbor_heu
            success_objectives_history.append(current_heu)
            print(f"[{iteration_count}] Pindah. Skor Baru: {current_heu}")
    end_time = time.process_time()
    duration = end_time - start_time
    print(f"Total Iterasi: {iteration_count}")
    print(f"Durasi Pencarian: {duration:.4f} detik")
    return current_state, objectives_history, success_objectives_history

def sideways_move_hc(sizes, initial_state, capacity, max_repeats=10):
    current_state = copy.deepcopy(initial_state)
    prev_state = copy.deepcopy(initial_state)
    current_heu = calculate_objective(initial_state, sizes, capacity)
    print(current_heu)
    success_objectives_history = [current_heu]
    objectives_history = [current_heu]
    iteration_count = 0
    start_time = time.process_time()
    print(f"[{iteration_count}] State Awal. Skor: {current_heu}")
    sideways_moves = 0
    while sideways_moves < max_repeats:
        iteration_count += 1
        all_neighbors = generate_all_neighbors(current_state, capacity, sizes)
        best_neighbor_state = None
        best_neighbor_heu = current_heu
        found_better_neighbor = False
        similar_neighbor_state = None
        similar_neighbor_heu = current_heu
        found_similar_neighbor = False
        for neighbor_state, heu_score in all_neighbors:
            objectives_history.append(heu_score)
            if heu_score < best_neighbor_heu:
                best_neighbor_heu = heu_score
                best_neighbor_state = neighbor_state
                found_better_neighbor = True
            elif heu_score == best_neighbor_heu:
                is_different = False
                if len(neighbor_state) != len(prev_state):
                    is_different = True
                else:
                    for bin1, bin2 in zip(neighbor_state, prev_state):
                        if sorted(bin1) != sorted(bin2):
                            is_different = True
                            break
                if is_different:
                    similar_neighbor_heu = heu_score
                    similar_neighbor_state = neighbor_state
                    found_similar_neighbor = True
        if found_better_neighbor:
            current_state = copy.deepcopy(best_neighbor_state)
            current_heu = best_neighbor_heu
            success_objectives_history.append(current_heu)
            print(f"[{iteration_count}] Pindah. Skor Baru: {current_heu}")
            sideways_moves = 0
        elif found_similar_neighbor:
            prev_state = copy.deepcopy(current_state)
            current_state = copy.deepcopy(similar_neighbor_state)
            current_heu = similar_neighbor_heu
            success_objectives_history.append(current_heu)
            print(f"[{iteration_count}] Pindah Samping. Skor Baru: {current_heu}")
            sideways_moves += 1
        else:
            break
    end_time = time.process_time()
    duration = end_time - start_time
    print(f"Total Iterasi: {iteration_count}")
    print(f"Durasi Pencarian: {duration:.4f} detik")
    return current_state, objectives_history, success_objectives_history

def random_state(sizes, capacity):
    item_ids = list(sizes.keys())
    random.shuffle(item_ids)
    state = []
    for item_id in item_ids:
        placed = False
        for bin in state:
            if sum(sizes[i] for i in bin) + sizes[item_id] <= capacity:
                bin.append(item_id)
                placed = True
                break
        if not placed:
            state.append([item_id])
    return state

def random_restart_hc(sizes, initial_state, capacity, max_restarts=10):
    current_state = copy.deepcopy(initial_state)
    current_heu = calculate_objective(initial_state, sizes, capacity)
    print(current_heu)
    success_objectives_history = [current_heu]
    objectives_history = [current_heu]
    iteration_count = 0
    start_time = time.process_time()
    print(f"[{iteration_count}] State Awal. Skor: {current_heu}")
    restarts = 0
    while True:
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
            iteration_count += 1
            print(f"[{iteration_count}] Pindah. Skor Baru: {current_heu}")
        elif restarts < max_restarts:
            current_state = copy.deepcopy(random_state(sizes, capacity))
            current_heu = calculate_objective(current_state, sizes, capacity)
            success_objectives_history.append(current_heu)
            restarts += 1
            iteration_count += 1
            print(f"[{iteration_count}] Restart. Skor: {current_heu}")
        else:
            break
    end_time = time.process_time()
    duration = end_time - start_time
    print(f"Total Iterasi: {iteration_count}")
    print(f"Durasi Pencarian: {duration:.4f} detik")
    return current_state, objectives_history, success_objectives_history

# Print output
def print_output(state, sizes, capacity):
    print(f"Total Kontainer Digunakan: {len(state)}")
    for i, bin in enumerate(state, 1):
        total = sum(sizes[item] for item in bin)
        print(f"{i}. Kontainer {i} (Total: {total}/{capacity}):")
        for item in bin:
            print(f"   - {item} ({sizes[item]})")