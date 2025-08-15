import excelReader as er
from meta import PersonalData, AlgorithmParameters
from datetime import datetime, timedelta, date
from timeUtils import timeToFloat
import random as rand

class AntPath:
    def __init__(self):
        self.len = 0
        self.time = 1
        self.value = 0

        self.start = datetime.now()
        self.timestamp = timedelta(seconds=1)

        self.orders = 0
        self.points = []
        self.info = ""

class Ant:
    path = AntPath()
    canContinue = True

    curOrder = -1
    # isLoaded = False
    haveToVisit = []

    visited = []
    startVertex = 0
    curVertex = startVertex

    def __init__(self, startVertex):
        self.path = AntPath()
        self.canContinue = True
        self.isLoaded = False

        self.visited = []
        self.haveToVisit = []
        self.startVertex = startVertex
        self.curVertex = self.startVertex

    def makeChoise(self, orders: list[er.CargoOrder], distance, time, pheromones, alpha, beta):
        if (len(self.path.points) == 0):
            self.path.points.append(self.curVertex)
            self.path.info += f"Из {PersonalData.home}:\n"
            self.visited.append(self.curVertex)
        
        neighbours = self.getNeighbours(distance, orders)
        
        if ((len(self.path.points) > 1 and self.path.points[-1] == self.startVertex)
            or self.path.len / 1000 > PersonalData.max_range
            or self.path.timestamp > timedelta(hours=PersonalData.max_time)
            or len(neighbours) == 0):
            self.canContinue = False
            return

        chooseProbability = []
        wish = []
        probability = []
        summaryWish = 0

        # Расчет "желания" агентов перейти в соседние вершины
        for to in neighbours:
            t = pheromones[self.curVertex][to]
            n = 1.0 / distance[self.curVertex][to]

            wish.append(pow(t, alpha) * pow(n, beta))
            summaryWish += wish[-1]
        
        # Расчет вероятностей перехода в соседние вершины
        for neighbour in range(len(neighbours)):
            probability.append(wish[neighbour] / summaryWish)
            if neighbour == 0:
                chooseProbability.append(probability[neighbour])
            else:
                chooseProbability.append(chooseProbability[neighbour - 1] + probability[neighbour])

        
        choose = rand.random()

        # Выбор следующей вершины
        for i in range(len(neighbours)):
            if choose <= chooseProbability[i]:
                next = neighbours[i]
                break

        # Установка времени начала работы
        if (not self.isLoaded and self.curVertex == self.startVertex):
            for i in range(len(orders)):
                if (orders[i].point_from == next):
                    self.curOrder = i
            self.path.start = orders[self.curOrder].date_from - timedelta(seconds=time[self.curVertex][next])

        if (not self.isLoaded and not next == self.startVertex):      
            self.isLoaded = True

            for i in range(len(orders)):
                if (orders[i].point_from == next):
                    self.curOrder = i
            
            if (self.path.start + self.path.timestamp < orders[self.curOrder].date_from and self.curVertex != self.startVertex):
                self.path.timestamp = orders[self.curOrder].date_from - self.path.start
                
            self.path.timestamp += orders[self.curOrder].time_from
            self.haveToVisit.append(orders[self.curOrder].points_to)
            self.path.info += f"Загрузка: {orders[self.curOrder].address_from}\n Разгрузка "

        elif (next != self.startVertex and self.isLoaded):
            self.haveToVisit.remove(next)
            self.path.value += orders[self.curOrder].stake * distance[self.curVertex][next] / 1000
            self.path.info += f"->{orders[self.curOrder].address_to}\n"

            curTime = self.path.start + self.path.timestamp
            unload_from = orders[self.curOrder].unload_from
            unload_before = orders[self.curOrder].unload_before
            if curTime.time() < unload_from:
                dt1 = datetime.combine(date.today(), unload_from)
                dt2 = datetime.combine(date.today(), curTime.time())
                self.path.timestamp += dt1 - dt2
            elif curTime.time() > unload_before:
                tmp = curTime.replace(day=(curTime.day+1), hour=0, minute=0)
                toMidnight = tmp - curTime
                tmp = curTime.replace(hour=unload_from.hour, minute=unload_from.minute)
                toUnload = tmp - curTime.replace(hour=0, minute=0)
                self.path.timestamp += toMidnight + toUnload

            self.path.timestamp += orders[self.curOrder].time_to

            if (len(self.haveToVisit) == 0):
                self.path.orders += 1
                self.curOrder = -1
                self.isLoaded = False

        elif (next == self.startVertex):
            self.path.info += f"Возврат к изначальному адресу"

        self.path.len += distance[self.curVertex][next]
        self.path.timestamp += timedelta(seconds=time[self.curVertex][next])

        self.path.points.append(next)
        self.visited.append(next)
        self.curVertex = next


    def getNeighbours(self, distance, orders):
        neighbours = []

        if (self.isLoaded):
            for to in self.haveToVisit:
                if (not self.visited.__contains__(to)):
                    neighbours.append(to)
        else:
            for to in [x.point_from for x in orders]:
                if (distance[self.curVertex][to] != 0 and not self.visited.__contains__(to)):
                    neighbours.append(to)

            if (self.curVertex != self.startVertex):
                neighbours.append(self.startVertex)
            else:
                tmp = []
                for x in neighbours:
                    if (distance[self.curVertex][x] < PersonalData.init_range * 1000):
                        tmp.append(x)
                neighbours = tmp

        return neighbours

class AntColony:
    distance = [[]]
    travel_time = [[]]
    pheromones = [[]]
    ants = [Ant(0)]

    # best = AntPath()
    bestPathes = [AntPath]
    
    iterations = 0

    def __init__(self, orders, distance, travel_time):
        self.coefAlpha = AlgorithmParameters.coefAlpha
        self.coefBeta = AlgorithmParameters.coefBeta

        self.minPheromone = AlgorithmParameters.minPheromone
        self.coefEvaporation = AlgorithmParameters.coefEvaporation
        self.coefQ = AlgorithmParameters.coefQ
        
        self.orders = orders
        self.distance = distance
        self.travel_time = travel_time

        self.bestPathes = []

        self.best = AntPath()

        summaryWeight = 0
        for row in distance:
            for elem in row:
                summaryWeight += elem
        self.coefQ *= summaryWeight

        numVertex = len(distance)
        self.pheromones = [[1.0 for j in range(numVertex)] for i in range(numVertex)]
        for i in range(numVertex):
            self.pheromones[i][i] = 0.0
    
    def SolveProblem(self):
        vertexNum = len(self.distance)

        if (vertexNum == 0):
            self.best = AntPath()
        
        maxIWI = AlgorithmParameters.maxIWI
        curIWI = 0

        bestPath = AntPath()
        bestPath.len = float("inf")

        while (curIWI != maxIWI):
            bestChanged = False
            self.iterations += 1

            localPheromoneUpdate = [[0 for j in range(vertexNum)] for i in range(vertexNum)]

            self.CreateAnts()

            for ant in self.ants:
                while (ant.canContinue):
                    ant.makeChoise(self.orders, self.distance, self.travel_time, self.pheromones, self.coefAlpha, self.coefBeta)
            
                antPath = ant.path
                if (antPath.points[0] == antPath.points[-1]
                    and antPath.len / 1000 < PersonalData.max_range
                    and antPath.timestamp < timedelta(hours=PersonalData.max_time)):

                    if (antPath.value / timeToFloat(antPath.timestamp) > bestPath.value / timeToFloat(bestPath.timestamp)):
                        bestPath = antPath
                        curIWI = 0
                        bestChanged = True
                    
                    for i in range(len(antPath.points) - 1):
                        localPheromoneUpdate[antPath.points[i]][antPath.points[i + 1]] += self.coefQ / antPath.len

                    if antPath.points in [x.points for x in self.bestPathes]:
                        continue
                    if len(self.bestPathes) > 0:
                        self.UpdateBest(antPath)
                    else:
                        self.bestPathes.append(antPath)
            
            if not bestChanged:
                curIWI += 1
            else:
                print(bestPath.points)

            self.UpdateGlobalPheromones(localPheromoneUpdate)

        self.best = bestPath
        return bestPath.points
    
    def UpdateBest(self, path:AntPath):
        best = self.bestPathes[-1]
        pathVal = path.value / timeToFloat(path.timestamp) 

        if (pathVal / (best.value / timeToFloat(best.timestamp)) < 0.4):
            return
        
        i = 0
        for el in self.bestPathes:
            if (pathVal > (el.value / timeToFloat(el.timestamp))):
                i += 1
            else:
                break
        self.bestPathes.insert(i, path)

        i = 0
        best = self.bestPathes[-1]
        for el in self.bestPathes:
            if ((el.value / timeToFloat(el.timestamp)) / (best.value / timeToFloat(best.timestamp)) < 0.4):
                i += 1
            else:
                break
        self.bestPathes = self.bestPathes[i:]


    def CreateAnts(self):
        self.ants.clear()
        antsNum = len(self.distance)
        for i in range(antsNum):
            self.ants.append(Ant(len(self.distance) - 1))

    def UpdateGlobalPheromones(self, lpu):
        size = len(lpu)

        for f in range(size):
            for t in range(size):
                self.pheromones[f][t] = (1 - self.coefEvaporation) * self.pheromones[f][t] + lpu[f][t]
                
                if (self.pheromones[f][t] < self.minPheromone and f != t):
                    self.pheromones[f][t] = self.minPheromone

    def getBest(self):
        print(self.best.value / (timeToFloat(self.best.timestamp)))
        print(self.best.points)

        self.bestPathes.reverse()
        return self.bestPathes