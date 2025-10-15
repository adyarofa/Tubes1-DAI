import json
import random
import math
import copy
import matplotlib.pyplot as plt
import time

# Fungsi first fit
def first_fit(kapasitas, barang):
    kontainer = []
    kapasitas_kontainer = []
    kapasitas_kontainer.append(0)
    kontainer.append([])
    curr_container = 1
    for item in barang:
        dapat_container = False
        for i in range(curr_container):
            if(kapasitas_kontainer[i] + item[1] <= kapasitas):
                dapat_container = True
                kapasitas_kontainer[i] += item[1]
                kontainer[i].append(item[0])
                break
        if not dapat_container:
            curr_container += 1
            kapasitas_kontainer.append(0)
            kontainer.append([])
            kapasitas_kontainer[curr_container - 1] += item[1]
            kontainer[curr_container - 1].append(item[0])
    return curr_container, kontainer, kapasitas_kontainer

# Fungsi objective
def obj_function(kapasitas, count_kontainer, kapasitas_kontainer):
    overload_total = 0
    overload_penalty = 1000
    count_kontainer_penalty = 10 
    vacancy_rate = 0
    vacancy_penalty = 1
    for i in range(count_kontainer):
        overload_total += max(0, kapasitas_kontainer[i] - kapasitas)
        vacancy_rate += max(0, kapasitas - kapasitas_kontainer[i])
    if count_kontainer > 0:
        vacancy_rate /= (count_kontainer * kapasitas)
    else:
        vacancy_rate = 0
    return (overload_total * overload_penalty) + (count_kontainer * count_kontainer_penalty) + (vacancy_rate * vacancy_penalty)

# Hitung objective dari state
def calculate_objective(state, sizes, capacity):
    num_bins = len(state)
    bin_sizes = [sum(sizes[item] for item in bin) for bin in state]
    return obj_function(capacity, num_bins, bin_sizes)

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

    return best_state, best_obj, objectives, probabilities, stuck_count

# Print output
def print_output(state, sizes, capacity):
    print(f"Total Kontainer Digunakan: {len(state)}")
    for i, bin in enumerate(state, 1):
        total = sum(sizes[item] for item in bin)
        print(f"{i}. Kontainer {i} (Total: {total}/{capacity}):")
        for item in bin:
            print(f"   - {item} ({sizes[item]})")

# Visualisasi
def visualize(state, sizes, capacity, title="Packing Visualization"):
    fig, axs = plt.subplots(1, len(state), figsize=(len(state)*3, 5))
    if len(state) == 1:
        axs = [axs]
    for i, bin in enumerate(state):
        items = sorted(bin, key=lambda x: sizes[x], reverse=True)
        bottom = 0
        for item in items:
            axs[i].bar(1, sizes[item], bottom=bottom)
            bottom += sizes[item]
            axs[i].text(1, bottom - sizes[item]/2, item, ha='center')
        axs[i].set_ylim(0, capacity)
        axs[i].set_title(f"Bin {i+1}\nTotal: {bottom}")
        axs[i].set_xticks([])
    plt.suptitle(title)
    plt.show()

# Main
file_path = "src/kontainer.json"
with open(file_path) as file:
    obj = json.load(file)
capacity = int(obj["kapasitas_kontainer"])
barang_dict = {item["id"]: item["ukuran"] for item in obj["barang"]}
barang_list = list(barang_dict.items())

# Jalankan 3 kali
results = []
for run in range(3):
    print(f"\nRun {run+1}:")
    start_time = time.time()

    # Initial state
    _, initial_state, _ = first_fit(capacity, barang_list)
    print("Initial State:")
    print_output(initial_state, barang_dict, capacity)
    visualize(initial_state, barang_dict, capacity, f"Initial Packing Run {run+1}")

    # Run SA
    best_state, best_obj, objectives, probabilities, stuck_count = simulated_annealing(initial_state, barang_dict, capacity)

    duration = time.time() - start_time

    print("\nBest State:")
    print_output(best_state, barang_dict, capacity)
    visualize(best_state, barang_dict, capacity, f"Best Packing Run {run+1}")

    print(f"Best Objective: {best_obj}")
    print(f"Duration: {duration:.2f} seconds")
    print(f"Frekuensi Stuck: {stuck_count}")

    # Plot objective vs iterasi
    plt.plot(objectives)
    plt.title(f"Objective Function over Iterations Run {run+1}")
    plt.xlabel("Iteration")
    plt.ylabel("Objective Value")
    plt.show()

    # Plot e^(deltaE/T) vs iterasi
    plt.plot(probabilities)
    plt.title(f"e^(deltaE/T) over Iterations Run {run+1}")
    plt.xlabel("Iteration")
    plt.ylabel("Probability")
    plt.show()

    results.append((best_obj, duration, stuck_count))