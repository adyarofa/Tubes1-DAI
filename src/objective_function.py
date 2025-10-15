def obj_function(kapasitas, count_kontainer, kapasitas_kontainer):
    overload_total = 0
    overload_penalty = 1000
    count_kontainer_penalty = 10
    vacancy_rate = 0
    vacanty_penalty = 1
    for i in range(count_kontainer):
        overload_total+=max(0, kapasitas_kontainer[i]-kapasitas)
        vacancy_rate+=max(0, kapasitas-kapasitas_kontainer[i])
    vacancy_rate/=count_kontainer*kapasitas
    return (overload_total*overload_penalty)+(count_kontainer*count_kontainer_penalty)+(vacancy_rate*vacanty_penalty)