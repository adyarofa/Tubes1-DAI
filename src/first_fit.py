def first_fit(kapasitas, barang):
    kontainer = []
    kapasitas_kontainer = []
    kapasitas_kontainer.append(0)
    kontainer.append([])
    curr_container = 1
    for item in barang:
        dapat_container = False
        for i in range(curr_container):
            if(kapasitas_kontainer[i]+item[1]<=kapasitas):
                dapat_container = True
                kapasitas_kontainer[i]+=item[1]
                kontainer[i].append(item[0])
                break
        if(not dapat_container):
            curr_container+=1
            kapasitas_kontainer.append(0)
            kontainer.append([])
            kapasitas_kontainer[curr_container-1]+=item[1]
            kontainer[curr_container-1].append(item[0])
    return curr_container, kontainer, kapasitas_kontainer
