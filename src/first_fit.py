def first_fit(kapasitas, barang_dict):
    kontainer = [[]]
    kapasitas_kontainer = [0]
    curr_container = 1
    for id, size in barang_dict.items():
        dapat_container = False
        for i in range(curr_container):
            if(kapasitas_kontainer[i]+size<=kapasitas):
                dapat_container = True
                kapasitas_kontainer[i]+=size
                kontainer[i].append(id)
                break
        if(not dapat_container):
            curr_container+=1
            kapasitas_kontainer.append(size)
            kontainer.append([id])
    return kontainer
