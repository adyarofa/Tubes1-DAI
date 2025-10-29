import matplotlib.pyplot as plt
import matplotlib.patches as patches


def visualize(state, sizes, capacity, title="Packing Visualization"):
    num_bins = len(state)
    
    plt.style.use('default')
    fig, axes = plt.subplots(1, num_bins, figsize=(3 * num_bins, 6))
    
    if num_bins == 1:
        axes = [axes]
    
    colors = plt.cm.tab10(range(10))
    item_colors = {}
    for i, item_id in enumerate(sizes.keys()):
        item_colors[item_id] = colors[i % 10]
    
    for i, container in enumerate(state):
        ax = axes[i]
        ax.set_ylim(0, capacity)
        ax.set_xlim(0, 1)
        
        total_load = sum(sizes[item] for item in container)
        ax.set_title(f"Bin {i+1}\n{total_load}/{capacity}")
        ax.set_xticks([])
        ax.set_ylabel('Capacity')
        
        bottom = 0
        sorted_items = sorted(container, key=lambda x: sizes[x], reverse=True)
        
        for item_id in sorted_items:
            item_size = sizes[item_id]
            rect = patches.Rectangle((0.1, bottom), 0.8, item_size,
                                    edgecolor='black',
                                    facecolor=item_colors[item_id],
                                    alpha=0.7)
            ax.add_patch(rect)
            ax.text(0.5, bottom + item_size/2, f"{item_id}\n({item_size})",
                   ha='center', va='center', fontweight='bold', fontsize=8)
            bottom += item_size
        
        ax.axhline(y=capacity, color='red', linestyle='--', linewidth=2)
    
    plt.suptitle(title, fontsize=14, fontweight='bold')
    plt.tight_layout()
    plt.show()

def plot_objectives(objectives, title="Objective Function over Iterations", xlabel="Iterations"):
    plt.style.use('default')
    
    plt.figure(figsize=(10, 6))
    plt.plot(objectives, marker='o', markersize=3, linewidth=1)
    plt.xlabel(xlabel)
    plt.ylabel('Objective Value')
    plt.title(title)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

def plot_ga_convergence(success_objectives_history, avg_history, worst_history, title="GA: Objective Function vs Generasi"):
    plt.style.use('default')
    
    iterations = range(len(success_objectives_history))
    
    plt.figure(figsize=(14, 6))
    
    plt.plot(iterations, success_objectives_history, 'go', markersize=4, label='Best (Min)', alpha=0.7)
    plt.plot(iterations, avg_history, 'o', color='orange', markersize=4, label='Average', alpha=0.7)
    plt.plot(iterations, worst_history, 'ro', markersize=4, label='Worst (Max)', alpha=0.7)
    
    plt.xlabel('Generasi', fontsize=12)
    plt.ylabel('Objective Value', fontsize=12)
    plt.title(title, fontsize=14)
    plt.legend(loc='upper right', fontsize=10)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()

def plot_ga_convergence_line(success_objectives_history, avg_history, worst_history, title="GA: Objective Function vs Iterasi"):
    plt.style.use('default')
    
    iterations = range(len(success_objectives_history))
    
    plt.figure(figsize=(12, 6))
    
    plt.plot(iterations, success_objectives_history, 'g-', linewidth=2, label='Best (Min)', marker='o', markersize=3, alpha=0.8)
    plt.plot(iterations, avg_history, '-', color='orange', linewidth=2, label='Average', marker='s', markersize=3, alpha=0.8)
    plt.plot(iterations, worst_history, 'r-', linewidth=2, label='Worst (Max)', marker='^', markersize=3, alpha=0.8)
    
    plt.xlabel('Iterasi', fontsize=12)
    plt.ylabel('Objective Value', fontsize=12)
    plt.title(title, fontsize=14, fontweight='bold')
    plt.legend(loc='best', fontsize=10)
    plt.grid(True, alpha=0.3, linestyle='--')
    plt.tight_layout()
    plt.show()