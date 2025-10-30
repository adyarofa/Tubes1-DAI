def first_fit(capacity, sizes):
    container = [[]]
    capacity_container = [0]
    curr_container = 1
    for id, size in sizes.items():
        dapat_container = False
        for i in range(curr_container):
            if(capacity_container[i]+size<=capacity):
                dapat_container = True
                capacity_container[i]+=size
                container[i].append(id)
                break
        if(not dapat_container):
            curr_container+=1
            capacity_container.append(size)
            container.append([id])
    return container
