from meta import TruckData, PersonalData, AlgorithmParameters
from PyQt5.QtCore import QSettings, QLocale
from PyQt5.QtWidgets import (
    QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QHBoxLayout,
    QComboBox, QTableWidget, QSplitter, QDialog, QGroupBox, QMessageBox
)
from PyQt5.QtGui import QRegion, QValidator, QIntValidator, QDoubleValidator
from PyQt5.QtWebEngineWidgets import QWebEngineView

# Этот класс позволяет обрезать нижние 15 пикселей карты
class CustomWebEngineView(QWebEngineView):
    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Обрезаем нижние 15 пикселей виджета карты
        self.setMask(QRegion(0, 0, self.width(), self.height() - 15))

# Кастомный QSplitter, который следит за минимальными размерами его виджетов.
class FixedSplitter(QSplitter):
    def __init__(self, orientation, minSize1, minSize2):
        super().__init__(orientation)
        self.minSize1 = minSize1
        self.minSize2 = minSize2
        # Подключаем сигнал, который вызывается при изменении размера splitter'а
        self.splitterMoved.connect(self.onSplitterMoved)
    
    def onSplitterMoved(self):
        sizes = self.sizes()
        corrected = False
        newSizes = sizes[:]
        if sizes[0] < self.minSize1:
            newSizes[0] = self.minSize1
            corrected = True 
        if sizes[1] < self.minSize2:
            newSizes[1] = self.minSize2
            corrected = True 
        if corrected:
            self.setSizes(newSizes)

# Новый класс, позволяющий задавать ширину столбцов в процентах
class PercentageTableWidget(QTableWidget):
    def __init__(self, percentages, parent=None):
        super().__init__(parent)
        self.percentages = percentages

    def resizeEvent(self, event):
        super().resizeEvent(event)
        # Берем доступную ширину viewport'а таблицы (без учета границ прокрутки)
        total_width = self.viewport().width()
        for col, pct in enumerate(self.percentages):
            self.setColumnWidth(col, int(total_width * pct))

class SettingsDialog(QDialog):
    def __init__(self, parent=None, isLoaded=False):
        super().__init__(parent)
        self.setWindowTitle("Настройки")
        self.setMinimumWidth(400)
        self.settings = QSettings("MyCompany", "RoutingApp")
        main_layout = QVBoxLayout(self)

        # Если настройки ещё не инициализированы (первый запуск) – используем значения из QSettings,
        # иначе – берём актуальные значения из классов meta.py.
        if not isLoaded:
            truck_type = self.settings.value("truck_type", "Открытый")
            max_volume = self.settings.value("max_volume", "100")
            max_load = self.settings.value("max_load", "1000")
            
            initial_position = self.settings.value("initial_position", "55.751244, 37.618423")
            max_route_length = self.settings.value("max_route_length", "50")
            max_route_time = self.settings.value("max_route_time", "3600")
            order_radius = self.settings.value("order_radius", "10")
            
            alpha = self.settings.value("alpha", "1")
            beta = self.settings.value("beta", "2")
            evaporation = self.settings.value("evaporation", "0.5")
            min_pheromone = self.settings.value("min_pheromone", "0.01")
            ant_pheromone = self.settings.value("ant_pheromone", "1")
            iterations = self.settings.value("iterations", "100")
            self.isLoaded = True
        else:
            truck_type = TruckData.truck_type
            max_volume = str(TruckData.max_volume)
            max_load = str(TruckData.max_weight)

            initial_position = PersonalData.home
            max_route_length = str(PersonalData.max_range)
            max_route_time = str(PersonalData.max_time)
            order_radius = str(PersonalData.init_range)
            
            alpha = str(AlgorithmParameters.coefAlpha)
            beta = str(AlgorithmParameters.coefBeta)
            evaporation = str(AlgorithmParameters.coefEvaporation)
            min_pheromone = str(AlgorithmParameters.minPheromone)
            ant_pheromone = str(AlgorithmParameters.coefQ)
            iterations = str(AlgorithmParameters.maxIWI)
        
        # Блок "Настройки грузовика"
        truck_group = QGroupBox("Настройки грузовика")
        truck_layout = QFormLayout()
        self.truck_type_combo = QComboBox()
        self.truck_type_combo.addItems(["Открытый", "Тентованный", "Рефрижератор"])
        self.truck_type_combo.setCurrentText(truck_type)
        self.max_volume_edit = QLineEdit(max_volume)
        self.max_volume_edit.setValidator(QDoubleValidator(1.0, 1000.0, 4, self))
        self.max_volume_edit.validator().setLocale(QLocale(QLocale.English))
        self.max_load_edit = QLineEdit(max_load)
        self.max_load_edit.setValidator(QDoubleValidator(1.0, 1000.0, 4, self))
        self.max_load_edit.validator().setLocale(QLocale(QLocale.English))
        truck_layout.addRow("Тип грузовика:", self.truck_type_combo)
        truck_layout.addRow("Макс. объём кузова (м³):", self.max_volume_edit)
        truck_layout.addRow("Макс. грузоподъемность (т):", self.max_load_edit)
        truck_group.setLayout(truck_layout)
        main_layout.addWidget(truck_group)

        # Блок "Настройки пользователя"
        user_group = QGroupBox("Настройки маршрута")
        user_layout = QFormLayout()
        self.initial_position_edit = QLineEdit(initial_position)
        self.max_route_length_edit = QLineEdit(max_route_length)
        self.max_route_length_edit.setValidator(QDoubleValidator(1.0, 1000.0, 4, self))
        self.max_route_length_edit.validator().setLocale(QLocale(QLocale.English))
        self.max_route_time_edit = QLineEdit(max_route_time)
        self.max_route_time_edit.setValidator(QDoubleValidator(1.0, 200.0, 4, self))
        self.max_route_time_edit.validator().setLocale(QLocale(QLocale.English))
        self.order_radius_edit = QLineEdit(order_radius)
        self.order_radius_edit.setValidator(QDoubleValidator(1.0, 100.0, 2, self))
        self.order_radius_edit.validator().setLocale(QLocale(QLocale.English))
        user_layout.addRow("Изначальная позиция:", self.initial_position_edit)
        user_layout.addRow("Макс. длина маршрута (км):", self.max_route_length_edit)
        user_layout.addRow("Макс. время маршрута (час):", self.max_route_time_edit)
        user_layout.addRow("Радиус взятия заказа (км):", self.order_radius_edit)
        user_group.setLayout(user_layout)
        main_layout.addWidget(user_group)

        # Блок "Настройки муравьиного алгоритма"
        ant_group = QGroupBox("Настройки муравьиного алгоритма")
        ant_layout = QFormLayout()
        self.alpha_edit = QLineEdit(alpha)
        self.alpha_edit.setValidator(QDoubleValidator(0.01, 10.0, 4, self))
        self.alpha_edit.validator().setLocale(QLocale(QLocale.English))
        self.beta_edit = QLineEdit(beta)
        self.beta_edit.setValidator(QDoubleValidator(0.01, 10.0, 4, self))
        self.beta_edit.validator().setLocale(QLocale(QLocale.English))
        self.evaporation_edit = QLineEdit(evaporation)
        self.evaporation_edit.setValidator(QDoubleValidator(0.01, 1.0, 4, self))
        self.evaporation_edit.validator().setLocale(QLocale(QLocale.English))
        self.min_pheromone_edit = QLineEdit(min_pheromone)
        self.min_pheromone_edit.setValidator(QDoubleValidator(0.0, 1.0, 4, self))
        self.min_pheromone_edit.validator().setLocale(QLocale(QLocale.English))
        self.ant_pheromone_edit = QLineEdit(ant_pheromone)
        self.ant_pheromone_edit.setValidator(QDoubleValidator(0.01, 1000.0, 4, self))
        self.ant_pheromone_edit.validator().setLocale(QLocale(QLocale.English))
        self.iterations_edit = QLineEdit(iterations)
        self.iterations_edit.setValidator(QIntValidator(1, 10000, self))
        ant_layout.addRow("Влияние феромона (α):", self.alpha_edit)
        ant_layout.addRow("Влияние расстояния (β):", self.beta_edit)
        ant_layout.addRow("Коэффициент испарения:", self.evaporation_edit)
        ant_layout.addRow("Мин. феромон:", self.min_pheromone_edit)
        ant_layout.addRow("Феромон в муравье:", self.ant_pheromone_edit)
        ant_layout.addRow("Количество итераций:", self.iterations_edit)
        ant_group.setLayout(ant_layout)
        main_layout.addWidget(ant_group)

        # Кнопки управления
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        apply_btn = QPushButton("Применить")
        apply_btn.clicked.connect(self.apply_meta)
        btn_layout.addWidget(apply_btn)
        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(self.save_settings)
        btn_layout.addWidget(save_btn)
        main_layout.addLayout(btn_layout)

    def validate_fields(self):
        # Для полей с валидаторами: список кортежей (поле, описание поля)
        fields_with_validators = [
            (self.max_volume_edit, "Макс. объём кузова"),
            (self.max_load_edit, "Макс. грузоподъемность"),
            (self.max_route_length_edit, "Макс. длина маршрута"),
            (self.max_route_time_edit, "Макс. время маршрута"),
            (self.order_radius_edit, "Радиус взятия заказа"),
            (self.alpha_edit, "Коэффициент альфа"),
            (self.beta_edit, "Коэффициент бета"),
            (self.evaporation_edit, "Коэффициент испарения"),
            (self.min_pheromone_edit, "Минимальный феромон"),
            (self.ant_pheromone_edit, "Феромон в муравье"),
            (self.iterations_edit, "Количество итераций"),
        ]
        
        # Проверяем каждое поле через его валидатор
        for field, field_name in fields_with_validators:
            validator = field.validator()
            if validator is not None:
                # Метод validate возвращает кортеж: (state, text, pos)
                state = validator.validate(field.text(), 0)[0]
                if state != QValidator.Acceptable:
                    QMessageBox.critical(self, "Ошибка",
                                        f"Поле '{field_name}' заполнено некорректно.")
                    return False

        return True

    def apply_meta(self):
        if not self.validate_fields():
            return
        
        truck_type = self.truck_type_combo.currentText()
        max_volume = self.max_volume_edit.text()
        max_load = self.max_load_edit.text()
        TruckData(truck_type, float(max_load), float(max_volume))

        init_range = self.order_radius_edit.text()
        max_range = self.max_route_length_edit.text()
        max_time = self.max_route_time_edit.text()
        home = self.initial_position_edit.text()
        PersonalData(float(init_range), float(max_range), float(max_time), home)

        coefAlpha = self.alpha_edit.text()
        coefBeta = self.beta_edit.text()
        minPheromone = self.min_pheromone_edit.text()
        coefEvaporation = self.evaporation_edit.text()
        coefQ = self.ant_pheromone_edit.text()
        maxIWI = self.iterations_edit.text()
        AlgorithmParameters(float(coefAlpha), float(coefBeta), float(minPheromone), float(coefEvaporation), float(coefQ), int(maxIWI))

        QMessageBox.information(self, "Применить", "Настройки применены!")

    def save_settings(self):
        if not self.validate_fields():
            return
        
        self.apply_meta()
        self.settings.setValue("truck_type", self.truck_type_combo.currentText())
        self.settings.setValue("max_volume", self.max_volume_edit.text())
        self.settings.setValue("max_load", self.max_load_edit.text())
        self.settings.setValue("initial_position", self.initial_position_edit.text())
        self.settings.setValue("max_route_length", self.max_route_length_edit.text())
        self.settings.setValue("max_route_time", self.max_route_time_edit.text())
        self.settings.setValue("order_radius", self.order_radius_edit.text())
        self.settings.setValue("alpha", self.alpha_edit.text())
        self.settings.setValue("beta", self.beta_edit.text())
        self.settings.setValue("evaporation", self.evaporation_edit.text())
        self.settings.setValue("min_pheromone", self.min_pheromone_edit.text())
        self.settings.setValue("ant_pheromone", self.ant_pheromone_edit.text())
        self.settings.setValue("iterations", self.iterations_edit.text())
        self.settings.setValue("settings_initialized", "true")