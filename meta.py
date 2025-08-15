class PersonalData:
    init_range = 5
    max_range = 100
    max_time = 6
    home = "Уфа, ул. Кирова, 102"

    def __init__(self, range, max_range, max_time, home):
        PersonalData.init_range = range
        PersonalData.max_range = max_range
        PersonalData.max_time = max_time
        PersonalData.home = home

class TruckData:
    truck_type = 'Открытый'
    max_weight = 120
    max_volume = 120

    def __init__(self, truck_type, max_weight, max_volume):
        TruckData.truck_type = truck_type
        TruckData.max_weight = max_weight
        TruckData.max_volume = max_volume

class AlgorithmParameters:
    coefAlpha = 1.0
    coefBeta = 2.0

    minPheromone = 0.05
    coefEvaporation = 0.05
    coefQ = 0.015

    maxIWI = 1000

    def __init__(self, alpha, beta, min, evaporation, quantity, iwi):
        AlgorithmParameters.coefAlpha = alpha
        AlgorithmParameters.coefBeta = beta
        AlgorithmParameters.minPheromone = min
        AlgorithmParameters.coefEvaporation = evaporation
        AlgorithmParameters.coefQ = quantity
        AlgorithmParameters.maxIWI = iwi
