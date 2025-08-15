import osmnx as ox
import networkx as nx
import matplotlib.pyplot as plt
import numpy as np
import folium

class Map:
    lenDistanceMatrix = [[]]
    timeDistanceMatrix = [[]]

    def __init__(self, placesList):
        # Указываем местоположение для получения графа дорог
        try:
            self.graph = ox.load_graphml("ufa_150.graphml")
        except:
            self.create_new_map("ufa", 150)
            self.graph = ox.load_graphml("ufa_150.graphml")
    
        self.place_name_from = placesList
        try:
            self.place_coord_from = list(map(lambda x: ox.geocode(x), self.place_name_from))
        except Exception as ex:
            raise Exception("Не все адреса были найдены!\nПроверьте корректность введенных данных\n" \
            "Попробуйте убрать слова и/или сокращения типа: д.; с.; п.; село; поселок; и т.п.")

        ptsX, ptsY = zip(*self.place_coord_from)
        nNodes = ox.nearest_nodes(self.graph, ptsY, ptsX)
        # dMTime = self.distanceMatrix(nNodes, weight='travel_time')
        # dMDist = self.distanceMatrix(nNodes)

    # Получаем граф дорог для указанного местоположения
    def create_new_map(self, place_name, radius):
        place_coord = ox.geocode(place_name)
        graph = ox.graph_from_point(center_point=(place_coord[0], place_coord[1]), dist=radius * 1000, dist_type='network', network_type='drive')

        graph = ox.add_edge_speeds(graph)
        graph = ox.add_edge_travel_times(graph)

        ox.save_graphml(graph, filepath=f"{place_name}_{radius}.graphml")

    def show(self):
        # Отображаем ребра графа дорог (если хотите отобразить отфильтрованный, то graph замените на filtered_graph)
        fig, ax = ox.plot_graph(self.graph, edge_color='white', edge_linewidth=0.5, node_size=0, show=False, close=False)
        for point in self.place_coord_from:
            ax.scatter(point[1], point[0], c="red")
        # ox.plot_graph_route(self.graph, route, ax=ax)
            
        # Показываем граф
        plt.show()

    def distanceMatrix(self, nNodes, weight='length'):
        # routes = []
        size = len(nNodes)
        dMatrix = np.zeros((size, size), dtype=float)
        for row in range(size):
            cnode = nNodes[row]
            for col in range(size):
                # print(f"[{row}:{col}]")
                tnode = nNodes[col]
                dMatrix[row, col] = nx.shortest_path_length(self.graph, cnode, tnode, weight=weight)

        if weight == "travel_time":
            self.timeDistanceMatrix = dMatrix
        if weight == "length":
            self.lenDistanceMatrix = dMatrix
    
    def getDistanceMatrix(self, weight='length'):
        if weight == "travel_time" and self.timeDistanceMatrix == [[]]:
            ptsX, ptsY = zip(*self.place_coord_from)
            nNodes = ox.nearest_nodes(self.graph, ptsY, ptsX)
            self.distanceMatrix(nNodes, weight='travel_time')

        if weight == "length" and self.lenDistanceMatrix == [[]]:
            ptsX, ptsY = zip(*self.place_coord_from)
            nNodes = ox.nearest_nodes(self.graph, ptsY, ptsX)
            self.distanceMatrix(nNodes, weight='length')
                        
        return self.lenDistanceMatrix if weight == 'length' else self.timeDistanceMatrix
        
    def buildMap(self, points, file_name):
        waypoints = [self.place_coord_from[i] for i in points]
        addresses = [self.place_name_from[i] for i in points]

        m = folium.Map(location=waypoints[0], zoom_start=10)

        for i in range(len(waypoints) - 1):
            segment_route = []
            start = waypoints[i]
            end = waypoints[i + 1]

            start_node = ox.distance.nearest_nodes(self.graph, X=start[1], Y=start[0])
            end_node = ox.distance.nearest_nodes(self.graph, X=end[1], Y=end[0])
            route_segment = nx.shortest_path(self.graph, start_node, end_node, weight='travel_time')
            
            segment_route.extend(route_segment)

            route_coords = [(self.graph.nodes[node]['y'], self.graph.nodes[node]['x']) for node in segment_route]

            folium.PolyLine(route_coords, color='red' if i % 2 == 1 else 'grey', weight=5, opacity=0.8).add_to(m)

        for i in range(len(waypoints) - 1):
            if i == 0:
                icon_color = '#4fc14f'
                name = "\"Депо\": " + addresses[0]
            else:
                icon_color = '#d9534f'
                name = addresses[i]

            div_icon = folium.DivIcon(html=f"""
                <div style="
                    position: relative;
                    display: inline-block;
                    width: 30px;
                    height: 30px;
                    background-color: {icon_color};
                    border-radius: 50%;
                    text-align: center;
                    line-height: 30px;
                    font-size: 16px;
                    font-weight: bold;
                    color: white;">
                    {i + 1}
                    <div style="
                        position: absolute;
                        bottom: -8px;
                        left: 50%;
                        transform: translateX(-50%);
                        width: 0;
                        height: 0;
                        border-left: 6px solid transparent;
                        border-right: 6px solid transparent;
                        border-top: 11px solid {icon_color};">
                    </div>
                </div>
                """, icon_size=(30, 41), icon_anchor=(15, 41))
            folium.Marker(location=waypoints[i], tooltip=name, icon=div_icon).add_to(m)

        # m.save(f"Maps\\{file_name}.html")
        m.save(file_name)
        print(f"Карта успешно создана и сохранена в файл {file_name}")