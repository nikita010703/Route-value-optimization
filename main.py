import os
import shutil
import maps as Maps
import excelReader as er
import AntColony as ant
import meta as mt
from datetime import datetime

class App:
    def Execute(filename, folder) -> list[ant.AntPath]:
        try:
            data = er.ExcelReader(filename)
        except Exception as ex:
            raise Exception("Неверная структура файла с грузами!")
        
        orders, points = data.getOrdersAndPoints()
        if len(orders) == 0 or len(points) == 0:
            raise Exception("Не найдено ни одного заказа!")
        points.append(mt.PersonalData.home)

        ufa = Maps.Map(points)

        start_map = datetime.now()
        try:
            distance = ufa.getDistanceMatrix()
            time = ufa.getDistanceMatrix(weight='travel_time')
        except:
            raise Exception("Не нашлось пути до одного или нескольких адресов!\n" \
            "Уберите все адреса, находящиеся на расстоянии более 150 км от Уфы")
        end_map = datetime.now()
        time_map = end_map - start_map

        start_algo = datetime.now()
        total_maps = 0
        for i in range(100):
            solver = ant.AntColony(orders, distance, time)
            solver.SolveProblem()
            best = solver.getBest()
            total_maps += len(best)

        avg_maps = total_maps / 100.0
        end_algo = datetime.now()
        time_algo = (end_algo - start_algo) / 100

        print(f"Среднее кол-во маршрутов: {avg_maps}")
        print(f"Время расчета алгоритма (ср): {time_algo}")
        
        if len(best[0].points) < 3:
            return []
        
        map_file = folder + "\\Maps"
        if os.path.exists(map_file):
            shutil.rmtree(map_file)
        os.mkdir(map_file)
        
        for i, path in enumerate(best):
            ufa.buildMap(path.points, f"{folder}\\Maps\\map_{i}.html")

        return best