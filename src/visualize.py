import matplotlib.pyplot as plt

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

def plot_objectives(objectives, text, x_label):
    plt.plot(objectives)
    plt.title(text)
    plt.xlabel(x_label)
    plt.ylabel("Objective Value")
    plt.show()