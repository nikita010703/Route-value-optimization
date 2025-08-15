import pandas as pd
import meta as mt
from datetime import datetime
from timeUtils import time_to_timedelta

class CargoOrder:
    point_from = 0
    address_from = ""
    time_from = ""
    date_from = ""

    points_to = 0
    address_to = ""
    time_to = ""
    unload_from =""
    unload_before = ""
    stake = 0

    def __init__(self, point_from, address_from, time_from, date_from,
                  points_to, address_to, time_to, unload_from, unload_before, stake):
        self.point_from = point_from
        self.address_from = address_from
        self.time_from = time_from
        self.date_from = date_from

        self.points_to = points_to
        self.address_to = address_to
        self.time_to = time_to
        self.unload_from = unload_from
        self.unload_before = unload_before
        self.stake = stake


class ExcelReader:

    def __init__(self, path):
        self.data = pd.read_excel(
            path,
            converters={
                "Время погрузки": lambda x: datetime.strptime(x, "%H:%M").time() if isinstance(x, str) else x,
                "Время разгрузки": lambda x: datetime.strptime(x, "%H:%M").time() if isinstance(x, str) else x,
                "Время приема": str
            },
            parse_dates=["Время отправления"]
        )
        self.filter_data()

    def filter_data(self):
        self.data = self.data[(self.data['Транспорт'] == mt.TruckData.truck_type)
                              & (self.data['Вес груза'].astype(float) < mt.TruckData.max_weight)
                              & (self.data['Объем груза'].astype(float) < mt.TruckData.max_volume)]   

    def getFrom(self):
        places_from = [el for el in self.data["Откуда"]]
        return places_from
    
    def getTo(self):
        places_to = [el for el in self.data["Куда"]]
        return places_to
    
    def getLabels(self):
        return self.data.columns
    
    def getOrdersAndPoints(self):
        orders = []
        points = []
        points_num = 0

        for i in self.data.values:
            tfrom, tbefore = i[-1].split("-")

            orders.append(CargoOrder(points_num, i[0], time_to_timedelta(i[3]), i[8],
                                     points_num + 1, i[1], time_to_timedelta(i[4]),
                                     datetime.strptime(tfrom, "%H:%M").time(),
                                     datetime.strptime(tbefore, "%H:%M").time(),
                                     i[2]))

            points.append(i[0])
            points.append(i[1])
            points_num += 2
        
        return orders, points