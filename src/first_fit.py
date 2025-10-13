def first_fit(kapasitas, barang):
    kontainer = []
    kapasitas_kontainer = []
    kapasitas_kontainer.append(0)
    kontainer.append([])
    curr_container = 1
    for item in barang:
        if(kapasitas_kontainer[curr_container-1]+item[1]<=kapasitas):
            kapasitas_kontainer[curr_container-1]+=item[1]
            kontainer[curr_container-1].append(item[0])
        else:
            curr_container+=1
            kapasitas_kontainer.append(0)
            kontainer.append([])
            kapasitas_kontainer[curr_container-1]+=item[1]
            kontainer[curr_container-1].append(item[0])
    return kontainer, kapasitas_kontainer
                
