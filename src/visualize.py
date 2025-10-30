from matplotlib import patches
import matplotlib.pyplot as plt

def visualize_pack(state, sizes, capacity, title="Packing Visualization"):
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

def plot_any(any, text, x_label, y_label):
    plt.style.use('default')
    plt.figure(figsize=(10, 6))
    plt.plot(any)
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(text)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.show()