import random
import math
import copy
import time
from first_fit import *
from objective_function import *
from visualize import *

# Fungsi neighbor
def get_neighbor(state, sizes, capacity):
    new_state = copy.deepcopy(state)
    move_type = random.choice([1, 2])
    if move_type == 1:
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
    else:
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

# Simulated annealing
def simulated_annealing(initial_state, sizes, capacity, max_iter=1000, initial_temp=100, cooling_rate=0.99):
    print(f"Jumlah iterasi maksimum: {max_iter}")
    print(f"Temperatur awal: {initial_temp}")
    print(f"Cooling rate: {cooling_rate}")
    start_time = time.time()
    current_state = initial_state
    current_obj = calculate_objective(current_state, sizes, capacity)
    best_state = copy.deepcopy(current_state)
    best_obj = current_obj
    objectives = [current_obj]
    probabilities = []
    stuck_count = 0 
    prev_obj = current_obj
    stuck_threshold = 10
    current_stuck = 0
    temp = initial_temp
    for i in range(max_iter):
        neighbor = get_neighbor(current_state, sizes, capacity)
        neighbor_obj = calculate_objective(neighbor, sizes, capacity)
        delta = neighbor_obj - current_obj
        if delta < 0:
            prob = 1.0
        else:
            prob = math.exp(-delta / temp) if temp > 0 else 0
        probabilities.append(prob)
        if delta < 0 or random.random() < prob:
            current_state = neighbor
            current_obj = neighbor_obj
            if current_obj < best_obj:
                best_state = copy.deepcopy(current_state)
                best_obj = current_obj
        objectives.append(current_obj)
        # Cek stuck
        if current_obj == prev_obj:
            current_stuck += 1
            if current_stuck >= stuck_threshold:
                stuck_count += 1
                current_stuck = 0
        else:
            current_stuck = 0
        prev_obj = current_obj
        temp *= cooling_rate
        if temp < 1:
            break
    duration = time.time() - start_time
    return best_state, best_obj, objectives, probabilities, stuck_count, duration

# Print output
def print_output(state, sizes, capacity):
    print(f"Total Kontainer Digunakan: {len(state)}")
    for i, bin in enumerate(state, 1):
        total = sum(sizes[item] for item in bin)
        print(f"{i}. Kontainer {i} (Total: {total}/{capacity}):")
        for item in bin:
            print(f"   - {item} ({sizes[item]})")