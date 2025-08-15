import sys
import os
import meta as mt
import main
import htmlCode
from timeUtils import timeToFloat, timeToStr
from CustomUIClasses import CustomWebEngineView, FixedSplitter, PercentageTableWidget, SettingsDialog
from PyQt5.QtCore import QUrl, Qt, QSettings, QThread, pyqtSignal
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFileDialog,
    QPushButton, QTableWidgetItem, QLabel, QMessageBox, QGroupBox, QProgressDialog
)

class CalculationWorker(QThread):
    resultReady = pyqtSignal(list)
    errorOccurred = pyqtSignal(str)  # сигнал для передачи сообщения об ошибке

    def __init__(self, xlsx_file_path, cur_file_folder, parent=None):
        super().__init__(parent)
        self.xlsx_file_path = xlsx_file_path
        self.cur_file_folder = cur_file_folder

    def run(self):
        try:
            routes = main.App.Execute(self.xlsx_file_path, self.cur_file_folder)
        except Exception as ex:
            # Эмитируем сигнал об ошибке и завершаем выполнение метода run
            self.errorOccurred.emit(str(ex))
            return
        self.resultReady.emit(routes)

# Основное окно приложения
class MapWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Программное обеспечение для построения междугородних маршрутов с учетом ресурсных ограничений")
        self.resize(1200, 800)
        self.routes = []
        self.orders = None
        self.settingsIsLoaded = False
        self.xlsx_file_path = None

        # При запуске – обновляем классы из сохраненных настроек
        self.apply_meta_settings()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Главный горизонтальный layout: слева панель управления, справа – карта и таблица
        main_layout = QHBoxLayout(central_widget)
        
        # Левый блок: панель управления
        left_panel = QWidget()
        left_layout = QVBoxLayout(left_panel)
        left_layout.setContentsMargins(5, 5, 5, 5)
        left_layout.setSpacing(10)
        
        # GroupBox с применёнными параметрами
        params_group = QGroupBox("Применённые параметры")
        params_layout = QVBoxLayout(params_group)
        self.applied_params_label = QLabel("")
        self.applied_params_label.setStyleSheet("font-size: 12px;")
        self.applied_params_label.setWordWrap(True)
        params_layout.addWidget(self.applied_params_label)
        
        # Кнопка "Изменить параметры" внутри GroupBox
        btn_settings = QPushButton("Изменить параметры")
        btn_settings.setMinimumWidth(150)
        btn_settings.clicked.connect(self.open_settings)
        # Создаем горизонтальный layout для выравнивания кнопки по правому краю
        h_layout = QHBoxLayout()
        h_layout.addStretch()
        h_layout.addWidget(btn_settings)
        params_layout.addLayout(h_layout)
        
        left_layout.addWidget(params_group)

        # Добавляем горизонтальный layout для кнопки выбора XLSX файла и метки с именем файла
        file_select_layout = QHBoxLayout()

        # Кнопка для выбора XLSX файла
        btn_select_xlsx = QPushButton("Выбрать файл с грузами")
        btn_select_xlsx.setMinimumWidth(150)
        btn_select_xlsx.clicked.connect(self.select_xlsx_file)
        file_select_layout.addWidget(btn_select_xlsx)

        # Метка для отображения выбранного файла
        self.label_file_name = QLabel("Файл не выбран")
        self.label_file_name.setStyleSheet("font-size: 12px;")
        file_select_layout.addWidget(self.label_file_name)

        # Добавляем горизонтальный layout в левый вертикальный layout
        left_layout.addLayout(file_select_layout)

        # Кнопка "Начать расчет" (оставлена ниже группы параметров)
        btn_start = QPushButton("Начать расчет")
        btn_start.clicked.connect(self.on_apply)
        left_layout.addWidget(btn_start)
        
        left_layout.addStretch()
        
        # Правый блок: карта и таблица
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(5)
        
        # Метка, отображающая номер выбранного маршрута (над картой)
        self.route_label = QLabel("Проведите расчет")
        self.route_label.setAlignment(Qt.AlignCenter)
        self.route_label.setStyleSheet("font-size: 16px; font-weight: bold;")
        right_layout.addWidget(self.route_label)
        
        # QSplitter для карты и таблицы
        right_splitter = FixedSplitter(Qt.Vertical, 200, 100)
        
        # Виджет карты
        self.browser = CustomWebEngineView()
        self.browser.setHtml(htmlCode.mainFrame())  # или просто setHtml(html_code) если базовый URL не нужен
        self.browser.setMinimumHeight(200)
        right_splitter.addWidget(self.browser)       

        # Таблица с результатами
        percentages = [0.06, 0.10, 0.16, 0.16, 0.16, 0.16, 0.10, 0.10]
        self.result_table = PercentageTableWidget(percentages)
        self.result_table.setColumnCount(8)
        self.result_table.setHorizontalHeaderLabels([
            "№", "Заказы", "Время в пути (час)",
            "Длина маршрута (км)", "Прибыль (руб.)", "Выгода в час (руб/ч)", "Показать", "Подробно"
        ])
        self.result_table.setMinimumHeight(100)
        right_splitter.addWidget(self.result_table)
        
        right_layout.addWidget(right_splitter)
        
        # Добавляем левый и правый блок в главный горизонтальный layout
        main_layout.addWidget(left_panel, 1)
        main_layout.addWidget(right_panel, 3)
        
        # Обновляем текст с применёнными параметрами
        self.updateAppliedParametersLabel()

    def updateAppliedParametersLabel(self):
        truck_info = (
            f"Грузовик: {mt.TruckData.truck_type}\n"
            f"Объём: {mt.TruckData.max_volume} м³\n"
            f"Грузоподъемность: {mt.TruckData.max_weight} т.\n"
        )
        personal_info = (
            f"Начало: {mt.PersonalData.home}\n"
            f"Макс. длина: {mt.PersonalData.max_range} км\n"
            f"Макс. время: {mt.PersonalData.max_time} ч\n"
            f"Радиус: {mt.PersonalData.init_range} км"
        )
        self.applied_params_label.setText(truck_info + "\n" + personal_info)

    def apply_meta_settings(self):
        settings = QSettings("MyCompany", "RoutingApp")

        truck_type = settings.value("truck_type", "Открытый")
        max_volume = settings.value("max_volume", "100")
        max_load = settings.value("max_load", "1000")
        mt.TruckData(truck_type, float(max_load), float(max_volume))

        init_range = settings.value("order_radius", "10")
        max_range = settings.value("max_route_length", "50")
        max_time = settings.value("max_route_time", "3600")
        home = settings.value("initial_position", "55.751244, 37.618423")
        mt.PersonalData(float(init_range), float(max_range), float(max_time), home)

        coefAlpha = settings.value("alpha", "1.0")
        coefBeta = settings.value("beta", "2.0")
        minPheromone = settings.value("min_pheromone", "0.05")
        coefEvaporation = settings.value("evoporation", "0.05")
        coefQ = settings.value("pheromone_quantity", "0.015")
        maxIWI = settings.value("iter_without_improvement", "1000")
        mt.AlgorithmParameters(float(coefAlpha), float(coefBeta), float(minPheromone), float(coefEvaporation), float(coefQ), int(maxIWI))

    def open_settings(self):
        dialog = SettingsDialog(self, self.settingsIsLoaded)
        self.settingsIsLoaded = True
        dialog.exec_()
        # После закрытия настроек – обновляем классы и поле с параметрами
        self.updateAppliedParametersLabel()
        
    def select_xlsx_file(self):
        options = QFileDialog.Options()
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Выберите файл с грузами",
            "",
            "Excel Files (*.xlsx)",
            options=options
        )
        if file_path:
            file_name = os.path.basename(file_path)
            self.label_file_name.setText(file_name)
            self.xlsx_file_path = file_path

    def on_apply(self):
        # Проверяем, выбран ли XLSX файл
        if not self.xlsx_file_path:
            QMessageBox.warning(self, "Ошибка", "Пожалуйста, выберите файл с заказами.")
            return
        
        # Создаем диалоговое окно с индикатором выполнения
        self.progress = QProgressDialog("Выполняется расчет, пожалуйста, подождите...", None, 0, 0, self)
        self.progress.setWindowTitle("Расчет выполняется")
        self.progress.setWindowModality(Qt.ApplicationModal)
        self.progress.setCancelButton(None)  # Отключаем кнопку отмены, если она не нужна
        self.progress.show()

        # Создаем и запускаем поток для выполнения расчета
        current_dir = os.path.abspath(os.path.dirname(__file__))
        self.worker = CalculationWorker(self.xlsx_file_path, current_dir, self)
        self.worker.resultReady.connect(self.on_calculation_finished)
        self.worker.errorOccurred.connect(self.on_calculation_error)
        self.worker.start()

    def on_calculation_finished(self, routes):
        # По завершении расчета закрываем диалог и обновляем UI
        self.progress.close()
        self.routes = routes

        current_dir = os.path.abspath(os.path.dirname(__file__))
        map_file = os.path.join(current_dir, "Maps\\", "map_0.html")
        if os.path.exists(map_file):
            self.browser.setUrl(QUrl.fromLocalFile(map_file))
            self.route_label.setText("Маршрут №1")
        else:
            self.browser.setHtml(htmlCode.notFound())
            self.route_label.setText("")

        
        # Заполнение таблицы результатами
        self.result_table.setRowCount(0)
        for i, route in enumerate(self.routes):
            row = self.result_table.rowCount()
            self.result_table.insertRow(row)
            self.result_table.setItem(row, 0, QTableWidgetItem(str(i + 1)))
            self.result_table.setItem(row, 1, QTableWidgetItem(str(route.orders)))
            self.result_table.setItem(row, 2, QTableWidgetItem(str(timeToStr(route.timestamp))))
            self.result_table.setItem(row, 3, QTableWidgetItem(str(round(route.len / 1000, 1))))
            self.result_table.setItem(row, 4, QTableWidgetItem(str(round(route.value))))
            self.result_table.setItem(row, 5, QTableWidgetItem(str(round(route.value / timeToFloat(route.timestamp)))))
            
            btn_show = QPushButton("Показать")
            btn_show.clicked.connect(lambda checked, r=row: self.on_show_clicked(r))
            self.result_table.setCellWidget(row, 6, btn_show)
            
            btn_details = QPushButton("Подробно")
            btn_details.clicked.connect(lambda checked, r=row: self.on_details_clicked(r))
            self.result_table.setCellWidget(row, 7, btn_details)
        
        self.updateAppliedParametersLabel()

    def on_calculation_error(self, error_message):
        self.progress.close()
        QMessageBox.warning(self, "Ошибка", error_message)

    def on_show_clicked(self, row):
        self.route_label.setText(f"Маршрут №{row + 1}")
        current_dir = os.path.abspath(os.path.dirname(__file__))
        map_file = os.path.join(current_dir, "Maps\\", f"map_{row}.html")
        self.browser.setUrl(QUrl.fromLocalFile(map_file))

    def on_details_clicked(self, row):
        route = self.routes[row]
        details = "Маршрут\n"
        headers = ["№", "Кол-во заказов", "Время в пути", "Длина маршрута", "Ожидаемая выгода", "Выгода в час"]
        for col in range(6):
            value = self.result_table.item(row, col).text()
            details += f"{headers[col]}: {value}\n"
        details += "\n" + route.info
        QMessageBox.information(self, "Детали маршрута", details)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MapWindow()
    window.show()
    sys.exit(app.exec_())
