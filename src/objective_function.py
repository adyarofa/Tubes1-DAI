def calculate_objective(state, sizes, capacity):
    num_bins = len(state)
    bin_sizes = [sum(sizes[item] for item in bin) for bin in state]
    return obj_function(capacity, num_bins, bin_sizes)

def obj_function(capacity, num_bins, bin_sizes):
    overload_total = 0
    overload_penalty = 1000
    num_bins_penalty = 10
    vacancy_rate = 0
    vacancy_penalty = 1
    for i in range(num_bins):
        overload_total+=max(0, bin_sizes[i]-capacity)
        vacancy_rate+=max(0, capacity-bin_sizes[i])
    vacancy_rate/=num_bins*capacity
    output = (overload_total*overload_penalty)+(num_bins*num_bins_penalty)+(vacancy_rate*vacancy_penalty)
    return float(f'{output:.3f}')