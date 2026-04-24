import numpy as np
import uuid
import csv
from osgeo import gdal, ogr
from qgis.PyQt.QtWidgets import (QDockWidget, QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                                 QLineEdit, QCheckBox, QPushButton, QDoubleSpinBox, QSpinBox,
                                 QListWidget, QComboBox, QRadioButton, QButtonGroup, 
                                 QTreeWidget, QTreeWidgetItem, QTabWidget, QGroupBox,
                                 QGraphicsView, QGraphicsScene, QScrollArea, QFileDialog, QFrame, QSplitter)
from qgis.PyQt.QtGui import QPainter, QPen, QPainterPath, QColor, QFont, QImage
from qgis.PyQt.QtCore import Qt, QVariant, QRectF, QPointF
from qgis.core import (QgsProject, QgsVectorLayer, QgsFeature, QgsGeometry, 
                       QgsField, QgsDistanceArea, QgsPointXY, QgsCoordinateTransform,
                       QgsRectangle, QgsRasterLayer, QgsSymbol, QgsRendererCategory, 
                       QgsCategorizedSymbolRenderer, QgsWkbTypes, QgsRaster)
from qgis.gui import QgsMapToolEmitPoint, QgsRubberBand
from qgis.PyQt.QtGui import QPainter, QPen, QPainterPath, QColor, QFont, QImage, QBrush
from osgeo import gdal, ogr, osr
import qgis.utils

# ==========================================
# 1. TỪ ĐIỂN NGÔN NGỮ (VI/RU/EN) ĐÃ CẬP NHẬT REFINE
# ==========================================
LANG_DICT = {
    'VI': {
        'dock_title': 'ColorSelect Ultimate v9 (Refine AI)',
        'tab_main': 'Trích xuất OBIA',
        'tab_tools': 'Phân tích Profile',
        'tab_settings': 'Cài đặt (Refine)',
        'lbl_tree': '1. Chọn dữ liệu đầu vào (Bands):',
        'btn_refresh': 'Làm mới danh sách',
        'lbl_thresh': '2. Thiết lập dung sai:',
        'lbl_thresh_e': 'Euclid:',
        'lbl_thresh_c': 'Cosine:',
        'lbl_mode': '3. Lấy mẫu màu:',
        'mode_pos': 'Đối tượng (+)',
        'mode_neg': 'Nền/Nhiễu (-)',
        'btn_pick': 'Bắt đầu Lấy mẫu',
        'btn_clear': 'Xoá tất cả mẫu',
        'chk_show_pts': 'Hiện điểm',
        'lbl_output': '4. Cài đặt Vector đầu ra:',
        'lbl_layer': 'Tên Layer:',
        'lbl_class': 'Lớp (Class):',
        'lbl_val': 'Mã (Value):',
        'chk_id': 'Tạo ID',
        'chk_area': 'Diện tích (m2)',
        'btn_run': 'THỰC HIỆN TRÍCH XUẤT',
        'grp_rasters': 'Xuất Raster khoảng cách',
        'chk_out_euclid': 'Tạo Raster Euclid',
        'chk_out_cosine': 'Tạo Raster Cosine',
        'grp_profile': 'Công cụ Lát cắt Đa lớp',
        'lbl_prof_bands': 'Chọn Layers/Bands để phân tích:',
        'btn_prof_draw': 'Vẽ đường cắt mới',
        'btn_prof_sel': 'Dùng Line đang chọn',
        'btn_prof_cl_line': 'Xóa đường cắt',
        'btn_prof_gen': 'TẠO / CẬP NHẬT ĐỒ THỊ',
        'btn_prof_clear': 'Xoá tất cả đồ thị',
        'lbl_cw': 'Rộng (W):',
        'lbl_ch': 'Cao (H):',
        'btn_csv': 'Lưu CSV',
        'btn_png': 'Lưu PNG',
        'btn_del': 'Xoá',
        'chart_dist': 'Khoảng cách',
        'msg_err_pos': 'Lỗi: Cần chọn ít nhất 1 điểm Đối tượng (+)!',
        'msg_err_input': 'Lỗi: Cần tích chọn ít nhất 1 Band dữ liệu đầu vào!',
        'msg_success': 'Thành công. Đã tạo Layer',
        # --- REFINE TEXTS ---
        'grp_refine': 'Tinh chỉnh Vùng chọn (AI Refine)',
        'lbl_ref_simp': 'Đơn giản hoá viền (Simplify):',
        'lbl_ref_smooth': 'Bo tròn góc (Round corners):',
        'lbl_ref_buf': 'Mở rộng/Thu hẹp (Buffer):',
        'lbl_ref_fill': 'Lấp lỗ hổng (Fill holes):',
        'lbl_ref_min_area': 'Diện tích tối thiểu (Min Area):',
        # --- TAB HISTOGRAM ---
        'tab_hist': 'Tách biệt (JM/Hist)',
        'grp_roi': '1. Vẽ Vùng Mẫu (ROIs)',
        'lbl_roi_cls': 'Tên Lớp (Class):',
        'btn_roi_draw': 'Vẽ Polygon (Chuột phải chốt)',
        'grp_hist_ana': '2. Phân tích Tách biệt',
        'lbl_hist_b': 'Chọn Bands:',
        'lbl_hist_c1': 'Lớp A (Target):',
        'lbl_hist_c2': 'So với:',
        'opt_all': 'Tất cả (1 vs All)',
        'btn_hist_run': 'TÍNH TOÁN & VẼ HISTOGRAM',
        'msg_err_geom': 'Vui lòng vẽ vùng mẫu Polygon!',
        'chart_val': 'Giá trị',
        'chart_pixels': 'điểm ảnh',
        'chart_mean': 'Trung bình',
        'chart_std': 'Độ lệch chuẩn',
        'chart_jm': 'Điểm JM',
        'chart_top_bands': 'BANDS TỐT NHẤT'
        # --- TAB HISTOGRAM ---
        # 'tab_hist': 'Tách biệt (JM/Hist)',
        # 'grp_roi': '1. Vẽ Vùng Mẫu (ROIs)',
        # 'lbl_roi_cls': 'Tên Lớp (Class):',
        # 'btn_roi_draw': 'Vẽ Polygon (Chuột phải chốt)',
        # 'grp_hist_ana': '2. Phân tích Tách biệt',
        # 'lbl_hist_b': 'Chọn Bands:',
        # 'lbl_hist_c1': 'Lớp A (Target):',
        # 'lbl_hist_c2': 'So với:',
        # 'opt_all': 'Tất cả (1 vs All)',
        # 'btn_hist_run': 'TÍNH TOÁN & VẼ HISTOGRAM',
    },
    'RU': {
        'dock_title': 'ColorSelect Ultimate v9 (Refine AI)',
        'tab_main': 'Экстракция OBIA',
        'tab_tools': 'Анализ Профиля',
        'tab_settings': 'Настройки (Refine)',
        'lbl_tree': '1. Выбор каналов (Bands):',
        'btn_refresh': 'Обновить',
        'lbl_thresh': '2. Допуски:',
        'lbl_thresh_e': 'Euclid:',
        'lbl_thresh_c': 'Cosine:',
        'lbl_mode': '3. Выборка цвета:',
        'mode_pos': 'Объект (+)',
        'mode_neg': 'Фон (-)',
        'btn_pick': 'Выбрать на карте',
        'btn_clear': 'Очистить образцы',
        'chk_show_pts': 'Показать точки',
        'lbl_output': '4. Настройки выхода:',
        'lbl_layer': 'Имя слоя:',
        'lbl_class': 'Класс:',
        'lbl_val': 'Код:',
        'chk_id': 'Создать ID',
        'chk_area': 'Площадь (м2)',
        'btn_run': 'ВЫПОЛНИТЬ',
        'grp_rasters': 'Вывод растров дистанции',
        'chk_out_euclid': 'Растр Euclid',
        'chk_out_cosine': 'Растр Cosine',
        'grp_profile': 'Инструменты профиля',
        'lbl_prof_bands': 'Выбрать каналы:',
        'btn_prof_draw': 'Новая линия',
        'btn_prof_sel': 'Из выделения',
        'btn_prof_cl_line': 'Удалить линию',
        'btn_prof_gen': 'ГЕНЕРИРОВАТЬ ГРАФИК',
        'btn_prof_clear': 'Очистить графики',
        'lbl_cw': 'Ширина (W):',
        'lbl_ch': 'Высота (H):',
        'btn_csv': 'Сохранить CSV',
        'btn_png': 'Сохранить PNG',
        'btn_del': 'Удалить',
        'chart_dist': 'Дистанция',
        'msg_err_pos': 'Ошибка: Нужна минимум 1 точка Объекта (+)!',
        'msg_err_input': 'Ошибка: Выберите минимум 1 канал (Band)!',
        'msg_success': 'Успешно. Создан слой',
        # --- REFINE TEXTS ---
        'grp_refine': 'Уточнение полигонов (AI Refine)',
        'lbl_ref_simp': 'Упростить контур (Simplify):',
        'lbl_ref_smooth': 'Скруглить углы (Round corners):',
        'lbl_ref_buf': 'Расширить/Сузить (Buffer):',
        'lbl_ref_fill': 'Заполнить дыры (Fill holes):',
        'lbl_ref_min_area': 'Мин. площадь (Min Area):',
        # --- TAB HISTOGRAM ---
        'tab_hist': 'Разделимость (Hist)',
        'grp_roi': '1. Области (ROIs)',
        'lbl_roi_cls': 'Класс:',
        'btn_roi_draw': 'Рисовать Polygon (ПКМ завершить)',
        'grp_hist_ana': '2. Анализ разделимости',
        'lbl_hist_b': 'Каналы:',
        'lbl_hist_c1': 'Класс A (Цель):',
        'lbl_hist_c2': 'Сравнить с:',
        'opt_all': 'Все (1 vs All)',
        'btn_hist_run': 'АНАЛИЗ & ГРАФИК',
        'msg_err_geom': 'Пожалуйста, нарисуйте полигон!',
        'chart_val': 'Значение',
        'chart_pixels': 'пикселей',
        'chart_mean': 'Среднее',
        'chart_std': 'СКО',
        'chart_jm': 'Показатель JM',
        'chart_top_bands': 'ЛУЧШИЕ КАНАЛЫ'

        # --- TAB HISTOGRAM ---
        # 'tab_hist': 'Разделимость (Hist)',
        # 'grp_roi': '1. Области (ROIs)',
        # 'lbl_roi_cls': 'Класс:',
        # 'btn_roi_draw': 'Рисовать Polygon (ПКМ завершить)',
        # 'grp_hist_ana': '2. Анализ разделимости',
        # 'lbl_hist_b': 'Каналы:',
        # 'lbl_hist_c1': 'Класс A (Цель):',
        # 'lbl_hist_c2': 'Сравнить с:',
        # 'opt_all': 'Все (1 vs All)',
        # 'btn_hist_run': 'АНАЛИЗ & ГРАФИК',
        # 'msg_err_geom': 'Пожалуйста, нарисуйте полигон!'
    },
    'EN': {
        'dock_title': 'ColorSelect Ultimate v9 (Refine AI)',
        'tab_main': 'OBIA Extraction',
        'tab_tools': 'Profile Analysis',
        'tab_settings': 'Settings (Refine)',
        'lbl_tree': '1. Select Inputs (Bands):',
        'btn_refresh': 'Refresh List',
        'lbl_thresh': '2. Set Tolerances:',
        'lbl_thresh_e': 'Euclid:',
        'lbl_thresh_c': 'Cosine:',
        'lbl_mode': '3. Color Sampling:',
        'mode_pos': 'Object (+)',
        'mode_neg': 'Background (-)',
        'btn_pick': 'Pick Points on Map',
        'btn_clear': 'Clear All Samples',
        'chk_show_pts': 'Show Points',
        'lbl_output': '4. Output Settings:',
        'lbl_layer': 'Layer Name:',
        'lbl_class': 'Class Name:',
        'lbl_val': 'Class Value:',
        'chk_id': 'Auto ID',
        'chk_area': 'Calc Area (m2)',
        'btn_run': 'RUN EXTRACTION',
        'grp_rasters': 'Export Distance Rasters',
        'chk_out_euclid': 'Euclid Distance Raster',
        'chk_out_cosine': 'Cosine Distance Raster',
        'grp_profile': 'Multi-layer Profile Tool',
        'lbl_prof_bands': 'Select Layers/Bands to plot:',
        'btn_prof_draw': 'Draw New Line',
        'btn_prof_sel': 'Use Selected Line',
        'btn_prof_cl_line': 'Clear Line',
        'btn_prof_gen': 'GENERATE / UPDATE CHART',
        'btn_prof_clear': 'Clear All Charts',
        'lbl_cw': 'Width (W):',
        'lbl_ch': 'Height (H):',
        'btn_csv': 'Save CSV',
        'btn_png': 'Save PNG',
        'btn_del': 'Delete',
        'chart_dist': 'Distance',
        'msg_err_pos': 'Error: Need at least 1 Object (+) point!',
        'msg_err_input': 'Error: Please check at least 1 Input Band!',
        'msg_success': 'Success. Created Layer',
        # --- REFINE TEXTS ---
        'grp_refine': 'Polygon Refinement (AI Refine)',
        'lbl_ref_simp': 'Simplify outline (Tolerance):',
        'lbl_ref_smooth': 'Round corners (Smooth):',
        'lbl_ref_buf': 'Expand/Contract (Buffer):',
        'lbl_ref_fill': 'Fill holes (Interior):',
        'lbl_ref_min_area': 'Min Area (Remove artifacts):',
        # --- TAB HISTOGRAM ---
        'tab_hist': 'Separability (Hist)',
        'grp_roi': '1. Draw ROIs',
        'lbl_roi_cls': 'Class Name:',
        'btn_roi_draw': 'Draw Polygon (Right-click finish)',
        'grp_hist_ana': '2. Separability Analysis',
        'lbl_hist_b': 'Select Bands:',
        'lbl_hist_c1': 'Class A (Target):',
        'lbl_hist_c2': 'Compare with:',
        'opt_all': 'All (1 vs All)',
        'btn_hist_run': 'CALCULATE & PLOT',
        'msg_err_geom': 'Please draw a polygon!',
        'chart_val': 'Value',
        'chart_pixels': 'pixels',
        'chart_mean': 'Mean',
        'chart_std': 'Std Dev',
        'chart_jm': 'JM Score',
        'chart_top_bands': 'TOP BANDS'
        # --- TAB HISTOGRAM ---
        # 'tab_hist': 'Separability (Hist)',
        # 'grp_roi': '1. Draw ROIs',
        # 'lbl_roi_cls': 'Class Name:',
        # 'btn_roi_draw': 'Draw Polygon (Right-click finish)',
        # 'grp_hist_ana': '2. Separability Analysis',
        # 'lbl_hist_b': 'Select Bands:',
        # 'lbl_hist_c1': 'Class A (Target):',
        # 'lbl_hist_c2': 'Compare with:',
        # 'opt_all': 'All (1 vs All)',
        # 'btn_hist_run': 'CALCULATE & PLOT',
        # 'msg_err_geom': 'Please draw a polygon!'
    }
}

# ==========================================
# 2. CÔNG CỤ BẢN ĐỒ
# ==========================================
class PointPickerTool(QgsMapToolEmitPoint):
    def __init__(self, canvas, dock):
        super().__init__(canvas)
        self.dock = dock
    def canvasReleaseEvent(self, e):
        self.dock.add_point(self.toMapCoordinates(e.pos()))

class ProfileLineTool(QgsMapToolEmitPoint):
    def __init__(self, canvas, callback):
        super().__init__(canvas)
        self.canvas = canvas
        self.callback = callback
        self.rb = QgsRubberBand(self.canvas, QgsWkbTypes.LineGeometry)
        self.rb.setColor(Qt.red)
        self.rb.setWidth(2)
        self.pt1 = None

    def canvasReleaseEvent(self, e):
        p = self.toMapCoordinates(e.pos())
        if self.pt1 is None:
            self.pt1 = p
            self.rb.reset(QgsWkbTypes.LineGeometry)
            self.rb.addPoint(p, True)
        else:
            self.rb.addPoint(p, True)
            self.callback(self.pt1, p)
            self.pt1 = None
            self.rb.reset(QgsWkbTypes.LineGeometry)
            self.canvas.unsetMapTool(self)

    def clear_band(self):
        self.rb.reset(QgsWkbTypes.LineGeometry)
        self.pt1 = None

class PolygonDrawTool(QgsMapToolEmitPoint):
    def __init__(self, canvas, callback):
        super().__init__(canvas)
        self.canvas = canvas
        self.callback = callback
        self.rb = QgsRubberBand(self.canvas, QgsWkbTypes.PolygonGeometry)
        self.rb.setColor(QColor(0, 255, 0, 100))
        self.rb.setWidth(2)
        self.points = []

    def canvasReleaseEvent(self, e):
        p = self.toMapCoordinates(e.pos())
        if e.button() == Qt.LeftButton:
            self.points.append(p)
            if len(self.points) > 0:
                self.rb.setToGeometry(QgsGeometry.fromPolygonXY([self.points]), None)
        elif e.button() == Qt.RightButton:
            if len(self.points) > 2:
                self.callback(self.points)
            self.points = []
            self.rb.reset(QgsWkbTypes.PolygonGeometry)

# ==========================================
# 3. WIDGET ĐỒ THỊ TƯƠNG TÁC
# ==========================================
class InteractiveChartView(QGraphicsView):
    def __init__(self, parent_widget):
        super().__init__()
        self.parent_widget = parent_widget
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.Antialiasing)
        
        self.crosshair = self.scene.addLine(0, 0, 0, 0, QPen(Qt.red, 1, Qt.DashLine))
        self.crosshair.setZValue(100)
        self.crosshair.setVisible(False)
        
        self.info_text = self.scene.addText("", QFont("Arial", 8, QFont.Bold))
        self.info_text.setDefaultTextColor(Qt.black)
        self.info_text.setZValue(100)
        self.info_text.setVisible(False)

    def mousePressEvent(self, event):
        pos = self.mapToScene(event.pos())
        self.parent_widget.handle_chart_click(pos.x(), pos.y())
        super().mousePressEvent(event)

class ProfileChartWidget(QFrame):
    def __init__(self, title, distances, profile_data, colors, chart_w=400, chart_h=200,txt=None):
        super().__init__()
        self.setFrameShape(QFrame.StyledPanel)
        self.setFrameShadow(QFrame.Raised)
        
        self.distances = distances
        self.profile_data = profile_data
        self.chart_w = chart_w
        self.chart_h = chart_h
        self.txt = txt or LANG_DICT['VI']
        
        layout = QVBoxLayout(self)
        header_lay = QHBoxLayout()
        header_lay.addWidget(QLabel(f"<b style='color:#2196F3'>{title}</b>"))
        
        btn_csv = QPushButton(self.txt['btn_csv'])
        btn_csv.clicked.connect(self.save_csv)
        btn_png = QPushButton(self.txt['btn_png'])
        btn_png.clicked.connect(self.save_png)
        btn_del = QPushButton(self.txt['btn_del'])
        btn_del.setStyleSheet("color: white; background: #F44336; font-weight: bold;")
        btn_del.setFixedWidth(50)
        btn_del.clicked.connect(self.deleteLater)
        
        header_lay.addWidget(btn_csv)
        header_lay.addWidget(btn_png)
        header_lay.addWidget(btn_del)
        layout.addLayout(header_lay)
        
        self.view = InteractiveChartView(self)
        self.view.setMinimumHeight(self.chart_h + 80)
        layout.addWidget(self.view)
        
        self.plot_data()

    def plot_data(self):
        self.view.scene.clear()
        self.view.crosshair = self.view.scene.addLine(0,0,0,0, QPen(Qt.red, 1, Qt.DashLine))
        self.view.crosshair.setVisible(False)
        self.view.info_text = self.view.scene.addText("", QFont("Arial", 8))
        self.view.info_text.setVisible(False)

        if len(self.distances) == 0: return

        self.max_d = max(self.distances) if max(self.distances) > 0 else 1
        self.min_v, self.max_v = float('inf'), float('-inf')

        for series in self.profile_data:
            vals = [v for v in series['data'] if not np.isnan(v)]
            if vals:
                self.min_v = min(self.min_v, min(vals))
                self.max_v = max(self.max_v, max(vals))

        if self.max_v == float('-inf'): return
        if self.max_v == self.min_v:
            self.max_v += 1
            self.min_v -= 1

        margin_l, margin_r, margin_t, margin_b = 50, 180, 20, 40
        self.view.scene.setSceneRect(-margin_l, -margin_t, self.chart_w + margin_l + margin_r, self.chart_h + margin_t + margin_b)
        
        font = QFont("Arial", 8)
        pen_grid = QPen(Qt.lightGray, 1, Qt.DotLine)
        pen_axis = QPen(Qt.black, 1.5)

        for i in range(6):
            y = self.chart_h - (i / 5.0) * self.chart_h
            val = self.min_v + (i / 5.0) * (self.max_v - self.min_v)
            self.view.scene.addLine(0, y, self.chart_w, y, pen_grid)
            t_y = self.view.scene.addText(f"{val:.3f}", font)
            t_y.setPos(-margin_l + 5, y - 10)
            
            x = (i / 5.0) * self.chart_w
            dist = (i / 5.0) * self.max_d
            self.view.scene.addLine(x, 0, x, self.chart_h, pen_grid)
            t_x = self.view.scene.addText(f"{dist:.1f}m", font)
            t_x.setPos(x - 15, self.chart_h + 5)

        self.view.scene.addLine(0, self.chart_h, self.chart_w, self.chart_h, pen_axis)
        self.view.scene.addLine(0, 0, 0, self.chart_h, pen_axis)

        for idx, series in enumerate(self.profile_data):
            path = QPainterPath()
            started = False
            for i, d in enumerate(self.distances):
                v = series['data'][i]
                if np.isnan(v): continue
                px = (d / self.max_d) * self.chart_w
                py = self.chart_h - ((v - self.min_v) / (self.max_v - self.min_v)) * self.chart_h
                if not started:
                    path.moveTo(px, py); started = True
                else:
                    path.lineTo(px, py)
            
            self.view.scene.addPath(path, QPen(series['color'], 1.5))
            
            leg_y = idx * 18
            self.view.scene.addLine(self.chart_w + 10, leg_y + 5, self.chart_w + 30, leg_y + 5, QPen(series['color'], 2))
            txt = self.view.scene.addText(series['name'], font)
            txt.setPos(self.chart_w + 32, leg_y - 5)

        self.view.fitInView(self.view.scene.sceneRect(), Qt.KeepAspectRatio)

    # def handle_chart_click(self, x, y):
    #     if x < 0 or x > self.chart_w: return
        
    #     ratio = x / self.chart_w
    #     target_dist = ratio * self.max_d
    #     idx = (np.abs(np.array(self.distances) - target_dist)).argmin()
        
    #     px = (self.distances[idx] / self.max_d) * self.chart_w
    #     self.view.crosshair.setLine(px, 0, px, self.chart_h)
    #     self.view.crosshair.setVisible(True)
        
    #     info = f"{self.txt['chart_dist']}: {self.distances[idx]:.1f}m\n"
    #     for series in self.profile_data:
    #         val = series['data'][idx]
    #         info += f"{series['name']}: {val:.4f}\n" if not np.isnan(val) else f"{series['name']}: NaN\n"
            
    #     self.view.info_text.setPlainText(info.strip())
    #     self.view.info_text.setPos(px + 5, 5)
    #     self.view.info_text.setVisible(True)

    def handle_chart_click(self, x, y):
        if x < 0 or x > self.chart_w: return
        found = [b for b in self.bins_data if b['x'] <= x <= b['x']+b['w']]
        if not found: return
        px = found[0]['x'] + found[0]['w']/2
        self.view.crosshair.setLine(px, 0, px, self.chart_h); self.view.crosshair.setVisible(True)
        
        # Sử dụng từ điển để đổi chữ "Giá trị" và "điểm ảnh"
        lbl_val = self.txt.get('chart_val', 'Value')
        lbl_px = self.txt.get('chart_pixels', 'pixels')
        
        info = f"{lbl_val}: ~{found[0]['val']:.3f}\n"
        for f in found: 
            info += f"{f['name']}: {f['freq']} {lbl_px}\n"
            
        self.view.info_text.setPlainText(info.strip())
        self.view.info_text.setPos(px+5, 5); self.view.info_text.setVisible(True)

    def save_csv(self):
        path, _ = QFileDialog.getSaveFileName(self, "Lưu dữ liệu CSV", "", "CSV Files (*.csv)")
        if not path: return
        with open(path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            headers = ['Distance_m'] + [s['name'] for s in self.profile_data]
            writer.writerow(headers)
            for i in range(len(self.distances)):
                row = [self.distances[i]] + [s['data'][i] for s in self.profile_data]
                writer.writerow(row)

    def save_png(self):
        path, _ = QFileDialog.getSaveFileName(self, "Lưu hình ảnh", "", "PNG Files (*.png)")
        if not path: return
        rect = self.view.scene.sceneRect()
        scale = 3.0
        img = QImage(int(rect.width() * scale), int(rect.height() * scale), QImage.Format_ARGB32)
        img.fill(Qt.white)
        
        painter = QPainter(img)
        painter.setRenderHint(QPainter.Antialiasing)
        self.view.scene.render(painter)
        painter.end()
        img.save(path)

class HistogramChartWidget(QFrame):
    def __init__(self, title, hist_data, chart_w=400, chart_h=200, txt=None, stats_info=""):
        super().__init__()
        self.setFrameShape(QFrame.StyledPanel)
        self.setFrameShadow(QFrame.Raised)
        self.hist_data = hist_data 
        self.chart_w = chart_w
        self.chart_h = chart_h
        self.bins_data = [] 
        self.txt = txt or LANG_DICT['VI']
        self.stats_info = stats_info
        self.safe_title = title.replace(" ", "_").replace(":", "") # Tên file mặc định an toàn
        
        layout = QVBoxLayout(self)
        header_lay = QHBoxLayout()
        header_lay.addWidget(QLabel(f"<b style='color:#9C27B0'>{title}</b>"))
        
        btn_csv = QPushButton(self.txt.get('btn_csv', 'Lưu CSV'))
        btn_csv.clicked.connect(self.save_csv)
        btn_png = QPushButton(self.txt.get('btn_png', 'Lưu PNG'))
        btn_png.clicked.connect(self.save_png)
        btn_del = QPushButton(self.txt.get('btn_del', 'Xoá'))
        btn_del.setStyleSheet("color: white; background: #F44336; font-weight: bold;")
        btn_del.clicked.connect(self.deleteLater)
        
        header_lay.addWidget(btn_csv); header_lay.addWidget(btn_png); header_lay.addWidget(btn_del)
        layout.addLayout(header_lay)
        
        self.view = InteractiveChartView(self)
        self.view.setMinimumHeight(self.chart_h + 80)
        layout.addWidget(self.view)
        self.plot_data()

    def plot_data(self):
        if not self.hist_data: return
        all_vals = np.concatenate([d['data'] for d in self.hist_data if len(d['data'])>0])
        if len(all_vals) == 0: return
        min_v, max_v = np.percentile(all_vals, 1), np.percentile(all_vals, 99)
        bins = np.linspace(min_v, max_v, 40)
        
        m_l, m_r, m_t, m_b = 50, 220, 20, 40
        self.view.scene.setSceneRect(-m_l, -m_t, self.chart_w + m_l + m_r, self.chart_h + m_t + m_b)
        
        max_freq = 0; hists = []
        for s in self.hist_data:
            freq, _ = np.histogram(s['data'], bins=bins)
            hists.append({'name': s['name'], 'color': s['color'], 'freq': freq})
            max_freq = max(max_freq, max(freq))
            
        if max_freq == 0: max_freq = 1
        font, p_grid, p_ax = QFont("Arial", 8), QPen(Qt.lightGray, 1, Qt.DotLine), QPen(Qt.black, 1.5)
        
        for i in range(6):
            y = self.chart_h - (i/5.0)*self.chart_h; val = (i/5.0)*max_freq
            self.view.scene.addLine(0, y, self.chart_w, y, p_grid); self.view.scene.addText(f"{int(val)}", font).setPos(-m_l+5, y-10)
            x = (i/5.0)*self.chart_w; b_val = min_v + (i/5.0)*(max_v - min_v)
            self.view.scene.addLine(x, 0, x, self.chart_h, p_grid); self.view.scene.addText(f"{b_val:.3f}", font).setPos(x-15, self.chart_h+5)
            
        self.view.scene.addLine(0, self.chart_h, self.chart_w, self.chart_h, p_ax); self.view.scene.addLine(0, 0, 0, self.chart_h, p_ax)
        
        bin_w = self.chart_w / (len(bins)-1)
        for h in hists:
            c = QColor(h['color']); c.setAlpha(120); brush = QBrush(c); pen = QPen(h['color'], 1)
            for i, f in enumerate(h['freq']):
                if f == 0: continue
                bh = (f/max_freq)*self.chart_h; rx, ry = i*bin_w, self.chart_h - bh
                self.view.scene.addRect(rx, ry, bin_w, bh, pen, brush)
                self.bins_data.append({'x': rx, 'w': bin_w, 'val': (bins[i]+bins[i+1])/2, 'freq': f, 'name': h['name']})
                
        for idx, h in enumerate(hists):
            leg_y = idx * 18
            self.view.scene.addRect(self.chart_w+10, leg_y+2, 12, 12, QPen(h['color'],1), QBrush(QColor(h['color']).lighter(150)))
            self.view.scene.addText(h['name'], font).setPos(self.chart_w+25, leg_y-5)
            
        # Thêm khung Thống kê (Mean, Std, JM Score)
        if self.stats_info:
            txt_item = self.view.scene.addText(self.stats_info, QFont("Arial", 8))
            txt_item.setPos(self.chart_w + 10, len(hists) * 18 + 15)

        self.view.fitInView(self.view.scene.sceneRect(), Qt.KeepAspectRatio)

    def handle_chart_click(self, x, y):
        if x < 0 or x > self.chart_w: return
        found = [b for b in self.bins_data if b['x'] <= x <= b['x']+b['w']]
        if not found: return
        px = found[0]['x'] + found[0]['w']/2
        self.view.crosshair.setLine(px, 0, px, self.chart_h); self.view.crosshair.setVisible(True)
        info = f"Giá trị: ~{found[0]['val']:.3f}\n"
        for f in found: info += f"{f['name']}: {f['freq']} pixels\n"
        self.view.info_text.setPlainText(info.strip()); self.view.info_text.setPos(px+5, 5); self.view.info_text.setVisible(True)
    def save_csv(self):
        from qgis.core import QgsSettings
        import os
        settings = QgsSettings()
        last_dir = settings.value("ColorSelect/last_dir", "")
        default_path = os.path.join(last_dir, self.safe_title + ".csv")

        path, _ = QFileDialog.getSaveFileName(self, self.txt.get('btn_csv', 'Lưu CSV'), default_path, "CSV Files (*.csv)")
        if not path: return
        
        # Lưu lại đường dẫn vừa chọn vào bộ nhớ QGIS
        settings.setValue("ColorSelect/last_dir", os.path.dirname(path))
        
        with open(path, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f); w.writerow(['Class', 'Value'])
            for s in self.hist_data:
                for v in s['data']: w.writerow([s['name'], v])
                
    def save_png(self):
        from qgis.core import QgsSettings
        import os
        settings = QgsSettings()
        last_dir = settings.value("ColorSelect/last_dir", "")
        default_path = os.path.join(last_dir, self.safe_title + ".png")

        path, _ = QFileDialog.getSaveFileName(self, self.txt.get('btn_png', 'Lưu PNG'), default_path, "PNG Files (*.png)")
        if not path: return
        
        # Lưu lại đường dẫn vừa chọn vào bộ nhớ QGIS
        settings.setValue("ColorSelect/last_dir", os.path.dirname(path))
        
        rect = self.view.scene.sceneRect(); img = QImage(int(rect.width() * 3), int(rect.height() * 3), QImage.Format_ARGB32); img.fill(Qt.white)
        p = QPainter(img); p.setRenderHint(QPainter.Antialiasing); self.view.scene.render(p); p.end(); img.save(path)

    # def save_csv(self):
    #     path, _ = QFileDialog.getSaveFileName(self, "Lưu CSV", self.safe_title + ".csv", "CSV Files (*.csv)")
    #     if not path: return
    #     with open(path, 'w', newline='', encoding='utf-8') as f:
    #         w = csv.writer(f); w.writerow(['Class', 'Value'])
    #         for s in self.hist_data:
    #             for v in s['data']: w.writerow([s['name'], v])
                
    # def save_png(self):
    #     path, _ = QFileDialog.getSaveFileName(self, "Lưu PNG", self.safe_title + ".png", "PNG Files (*.png)")
    #     if not path: return
    #     rect = self.view.scene.sceneRect(); img = QImage(int(rect.width() * 3), int(rect.height() * 3), QImage.Format_ARGB32); img.fill(Qt.white)
    #     p = QPainter(img); p.setRenderHint(QPainter.Antialiasing); self.view.scene.render(p); p.end(); img.save(path)

# ==========================================
# 4. GIAO DIỆN CHÍNH (DOCK WIDGET)
# ==========================================
class ColorSelectDock(QDockWidget):
    def __init__(self, parent=None):
        super(ColorSelectDock, self).__init__("ColorSelect Ultimate v9", parent)
        self.setAllowedAreas(Qt.LeftDockWidgetArea | Qt.RightDockWidgetArea)
        self.canvas = qgis.utils.iface.mapCanvas()
        
        self.pos_points = []
        self.neg_points = []
        self.current_lang = 'VI'
        self.current_profile_line = None 
        self.colors = [Qt.red, Qt.blue, Qt.darkGreen, Qt.magenta, Qt.darkCyan, Qt.darkYellow, Qt.black]
        
        self.init_layers()
        self.setup_ui()
        
        self.point_tool = PointPickerTool(self.canvas, self)
        self.profile_tool = ProfileLineTool(self.canvas, self.on_profile_drawn)
        
        self.update_ui_texts()
        self.populate_layers()

    def setup_ui(self):
        self.main_widget = QWidget()
        main_layout = QVBoxLayout(self.main_widget)
        
        lang_layout = QHBoxLayout()
        self.combo_lang = QComboBox()
        self.combo_lang.addItems(['VI', 'RU','EN']) 
        self.combo_lang.currentIndexChanged.connect(self.change_language)
        lang_layout.addWidget(QLabel("Language:"))
        lang_layout.addWidget(self.combo_lang)
        main_layout.addLayout(lang_layout)

        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)
        
        # ================== TAB 1: OBIA ==================
        self.tab1 = QWidget()
        tab1_layout = QVBoxLayout(self.tab1)
        
        self.lbl_tree = QLabel()
        tab1_layout.addWidget(self.lbl_tree)
        self.tree_layers = QTreeWidget()
        self.tree_layers.setHeaderHidden(True)
        tab1_layout.addWidget(self.tree_layers, 1) 
        
        self.btn_refresh = QPushButton()
        self.btn_refresh.clicked.connect(self.populate_layers)
        tab1_layout.addWidget(self.btn_refresh)
        
        self.lbl_thresh = QLabel()
        tab1_layout.addWidget(self.lbl_thresh)
        
        t_lay = QHBoxLayout()
        self.lbl_te = QLabel(); self.thresh_e = QDoubleSpinBox(); self.thresh_e.setValue(0.15)
        self.lbl_tc = QLabel(); self.thresh_c = QDoubleSpinBox(); self.thresh_c.setDecimals(4); self.thresh_c.setValue(0.005)
        t_lay.addWidget(self.lbl_te); t_lay.addWidget(self.thresh_e)
        t_lay.addWidget(self.lbl_tc); t_lay.addWidget(self.thresh_c)
        tab1_layout.addLayout(t_lay)

        self.lbl_mode = QLabel("3. Lấy mẫu màu (Nguồn mẫu):")
        self.lbl_mode.setStyleSheet("font-weight: bold;")
        tab1_layout.addWidget(self.lbl_mode)
        
        # --- THÊM CHỌN NGUỒN MẪU ---
        src_lay = QHBoxLayout()
        self.r_src_click = QRadioButton("Click bản đồ (Thủ công)"); self.r_src_click.setChecked(True)
        self.r_src_layer = QRadioButton("Từ Layer Mẫu (ROI)")
        self.src_grp = QButtonGroup(); self.src_grp.addButton(self.r_src_click); self.src_grp.addButton(self.r_src_layer)
        src_lay.addWidget(self.r_src_click); src_lay.addWidget(self.r_src_layer)
        tab1_layout.addLayout(src_lay)
        
        # --- TRƯỜNG HỢP: CLICK THỦ CÔNG ---
        self.w_src_click = QWidget(); l_click = QVBoxLayout(self.w_src_click); l_click.setContentsMargins(0,0,0,0)
        m_lay = QHBoxLayout()
        self.r_pos = QRadioButton("Đối tượng (+)"); self.r_pos.setChecked(True)
        self.r_neg = QRadioButton("Nền (-)")
        self.m_grp = QButtonGroup(); self.m_grp.addButton(self.r_pos); self.m_grp.addButton(self.r_neg)
        m_lay.addWidget(self.r_pos); m_lay.addWidget(self.r_neg)
        l_click.addLayout(m_lay)

        p_lay = QHBoxLayout()
        self.btn_pk = QPushButton("Lấy mẫu"); self.btn_pk.setStyleSheet("background:#2196F3; color:white;")
        self.btn_pk.clicked.connect(self.activate_pt_tool)
        self.chk_pts = QCheckBox("Hiện điểm"); self.chk_pts.setChecked(True)
        self.chk_pts.stateChanged.connect(self.toggle_pts)
        p_lay.addWidget(self.btn_pk); p_lay.addWidget(self.chk_pts)
        l_click.addLayout(p_lay)
        
        self.lst_pts = QListWidget(); self.lst_pts.setMaximumHeight(60)
        l_click.addWidget(self.lst_pts)
        
        btn_lay = QHBoxLayout()
        self.btn_del_pt = QPushButton("Xóa điểm chọn")
        self.btn_del_pt.clicked.connect(self.delete_selected_point)
        self.btn_cl = QPushButton("Xóa tất cả")
        self.btn_cl.clicked.connect(self.clear_points)
        btn_lay.addWidget(self.btn_del_pt); btn_lay.addWidget(self.btn_cl)
        l_click.addLayout(btn_lay)
        tab1_layout.addWidget(self.w_src_click)

        # --- TRƯỜNG HỢP: LAYER MẪU (ROI) ---
        self.w_src_layer = QWidget(); l_layer = QVBoxLayout(self.w_src_layer); l_layer.setContentsMargins(0,0,0,0)
        h1 = QHBoxLayout(); self.cb_t1_lyr = QComboBox(); self.cb_t1_fld = QComboBox()
        self.cb_t1_lyr.currentIndexChanged.connect(self.update_roi_fields)
        self.cb_t1_fld.currentIndexChanged.connect(self.update_class_combos)
        h1.addWidget(QLabel("Layer:")); h1.addWidget(self.cb_t1_lyr); h1.addWidget(QLabel("Cột:")); h1.addWidget(self.cb_t1_fld)
        h2 = QHBoxLayout(); self.cb_t1_pos = QComboBox(); self.cb_t1_neg = QComboBox()
        h2.addWidget(QLabel("Mẫu (+):")); h2.addWidget(self.cb_t1_pos); h2.addWidget(QLabel("Mẫu (-):")); h2.addWidget(self.cb_t1_neg)
        l_layer.addLayout(h1); l_layer.addLayout(h2)
        tab1_layout.addWidget(self.w_src_layer)
        self.w_src_layer.setVisible(False)
        
        # Liên kết ẩn hiện giao diện
        self.r_src_click.toggled.connect(lambda: self.w_src_click.setVisible(self.r_src_click.isChecked()))
        self.r_src_layer.toggled.connect(lambda: self.w_src_layer.setVisible(self.r_src_layer.isChecked()))

        self.lbl_out = QLabel("4. Cài đặt Vector/Raster đầu ra:"); self.lbl_out.setStyleSheet("font-weight: bold;")
        tab1_layout.addWidget(self.lbl_out)
        
        l_lay = QHBoxLayout(); self.lbl_l = QLabel("Tên:"); self.in_layer = QLineEdit('Result_OBIA')
        l_lay.addWidget(self.lbl_l); l_lay.addWidget(self.in_layer); tab1_layout.addLayout(l_lay)
        
        c_lay = QHBoxLayout(); self.lbl_c = QLabel("Class:"); self.in_class = QLineEdit('Water')
        self.lbl_v = QLabel("Mã:"); self.in_val = QLineEdit('1')
        c_lay.addWidget(self.lbl_c); c_lay.addWidget(self.in_class); c_lay.addWidget(self.lbl_v); c_lay.addWidget(self.in_val)
        tab1_layout.addLayout(c_lay)

        o_lay = QHBoxLayout()
        self.chk_id = QCheckBox("Tạo ID"); self.chk_id.setChecked(True)
        self.chk_area = QCheckBox("Diện tích"); self.chk_area.setChecked(True)
        self.chk_out_mask = QCheckBox("Xuất TIF Mask") # <-- TÍNH NĂNG MỚI NẰM Ở ĐÂY
        o_lay.addWidget(self.chk_id); o_lay.addWidget(self.chk_area); o_lay.addWidget(self.chk_out_mask)
        tab1_layout.addLayout(o_lay)
        
        self.btn_run = QPushButton("THỰC HIỆN TRÍCH XUẤT")
        self.btn_run.setStyleSheet("background:#4CAF50; color:white; font-weight:bold; padding:8px;")
        self.btn_run.clicked.connect(self.run_extraction)
        tab1_layout.addWidget(self.btn_run)
        
        self.tabs.addTab(self.tab1, "OBIA")

        # self.lbl_mode = QLabel()
        # tab1_layout.addWidget(self.lbl_mode)
        
        # m_lay = QHBoxLayout()
        # self.r_pos = QRadioButton(); self.r_pos.setChecked(True); self.r_neg = QRadioButton()
        # self.m_grp = QButtonGroup(); self.m_grp.addButton(self.r_pos); self.m_grp.addButton(self.r_neg)
        # m_lay.addWidget(self.r_pos); m_lay.addWidget(self.r_neg)
        # tab1_layout.addLayout(m_lay)

        # p_lay = QHBoxLayout()
        # self.btn_pk = QPushButton()
        # self.btn_pk.setStyleSheet("background:#2196F3; color:white;")
        # self.btn_pk.clicked.connect(self.activate_pt_tool)
        
        # self.chk_pts = QCheckBox(); self.chk_pts.setChecked(True)
        # self.chk_pts.stateChanged.connect(self.toggle_pts)
        # p_lay.addWidget(self.btn_pk); p_lay.addWidget(self.chk_pts)
        # tab1_layout.addLayout(p_lay)
        
        # self.lst_pts = QListWidget(); self.lst_pts.setMaximumHeight(60)
        # tab1_layout.addWidget(self.lst_pts)
        
        # self.btn_cl = QPushButton()
        # self.btn_cl.clicked.connect(self.clear_points)
        # tab1_layout.addWidget(self.btn_cl)

        # self.lbl_out = QLabel()
        # self.lbl_out.setStyleSheet("font-weight: bold;")
        # tab1_layout.addWidget(self.lbl_out)
        
        # l_lay = QHBoxLayout()
        # self.lbl_l = QLabel(); self.in_layer = QLineEdit('Result_OBIA')
        # l_lay.addWidget(self.lbl_l); l_lay.addWidget(self.in_layer)
        # tab1_layout.addLayout(l_lay)
        
        # c_lay = QHBoxLayout()
        # self.lbl_c = QLabel(); self.in_class = QLineEdit('Water')
        # self.lbl_v = QLabel(); self.in_val = QLineEdit('1')
        # c_lay.addWidget(self.lbl_c); c_lay.addWidget(self.in_class)
        # c_lay.addWidget(self.lbl_v); c_lay.addWidget(self.in_val)
        # tab1_layout.addLayout(c_lay)

        # o_lay = QHBoxLayout()
        # self.chk_id = QCheckBox(); self.chk_id.setChecked(True)
        # self.chk_area = QCheckBox(); self.chk_area.setChecked(True)
        # o_lay.addWidget(self.chk_id); o_lay.addWidget(self.chk_area)
        # tab1_layout.addLayout(o_lay)
        
        # self.btn_run = QPushButton()
        # self.btn_run.setStyleSheet("background:#4CAF50; color:white; font-weight:bold; padding:8px;")
        # self.btn_run.clicked.connect(self.run_extraction)
        # tab1_layout.addWidget(self.btn_run)
        
        # self.tabs.addTab(self.tab1, "OBIA")

        # ================== TAB 2: PROFILE ==================
        self.tab2 = QWidget()
        tab2_layout = QVBoxLayout(self.tab2)
        
        self.splitter = QSplitter(Qt.Vertical)
        
        top_widget = QWidget()
        top_layout = QVBoxLayout(top_widget)
        top_layout.setContentsMargins(0, 0, 0, 0)
        
        self.grp_ras = QGroupBox()
        grp_ras_layout = QVBoxLayout(self.grp_ras)
        self.chk_oe = QCheckBox()
        self.chk_oc = QCheckBox()
        grp_ras_layout.addWidget(self.chk_oe)
        grp_ras_layout.addWidget(self.chk_oc)
        top_layout.addWidget(self.grp_ras)
        
        self.grp_pro = QGroupBox()
        gp_lay = QVBoxLayout(self.grp_pro)
        self.lbl_pb = QLabel(); gp_lay.addWidget(self.lbl_pb)
        
        self.tree_prof = QTreeWidget()
        self.tree_prof.setHeaderHidden(True)
        gp_lay.addWidget(self.tree_prof, 1) 

        size_layout = QHBoxLayout()
        self.lbl_cw = QLabel()
        self.spin_cw = QSpinBox()
        self.spin_cw.setRange(200, 2000); self.spin_cw.setValue(400)
        
        self.lbl_ch = QLabel()
        self.spin_ch = QSpinBox()
        self.spin_ch.setRange(100, 2000); self.spin_ch.setValue(200)
        
        size_layout.addWidget(self.lbl_cw); size_layout.addWidget(self.spin_cw)
        size_layout.addWidget(self.lbl_ch); size_layout.addWidget(self.spin_ch)
        gp_lay.addLayout(size_layout)
        
        line_btns_lay = QHBoxLayout()
        self.btn_pro_d = QPushButton(); self.btn_pro_d.setStyleSheet("background:#FF9800; color:white;")
        self.btn_pro_d.clicked.connect(self.activate_prof_tool)
        self.btn_pro_s = QPushButton(); self.btn_pro_s.setStyleSheet("background:#9C27B0; color:white;")
        self.btn_pro_s.clicked.connect(self.use_selected_line)
        self.btn_pro_cl_line = QPushButton()
        self.btn_pro_cl_line.clicked.connect(self.clear_profile_line)
        line_btns_lay.addWidget(self.btn_pro_d); line_btns_lay.addWidget(self.btn_pro_s); line_btns_lay.addWidget(self.btn_pro_cl_line)
        gp_lay.addLayout(line_btns_lay)
        
        chart_btns_lay = QHBoxLayout()
        self.btn_pro_gen = QPushButton()
        self.btn_pro_gen.setStyleSheet("background:#4CAF50; color:white; font-weight:bold; padding:5px;")
        self.btn_pro_gen.clicked.connect(self.generate_chart)
        self.btn_pro_c = QPushButton()
        self.btn_pro_c.clicked.connect(self.clear_all_charts)
        chart_btns_lay.addWidget(self.btn_pro_gen); chart_btns_lay.addWidget(self.btn_pro_c)
        gp_lay.addLayout(chart_btns_lay)
        
        top_layout.addWidget(self.grp_pro)
        self.splitter.addWidget(top_widget)

        self.scroll_charts = QScrollArea()
        self.scroll_charts.setWidgetResizable(True)
        self.charts_container = QWidget()
        self.charts_layout = QVBoxLayout(self.charts_container)
        self.charts_layout.addStretch()
        self.scroll_charts.setWidget(self.charts_container)
        
        self.splitter.addWidget(self.scroll_charts)
        self.splitter.setSizes([300, 600]) 
        
        tab2_layout.addWidget(self.splitter)
        self.tabs.addTab(self.tab2, "Profile")

        # ================== TAB 3: SETTINGS (REFINE) ==================
        self.tab3 = QWidget()
        tab3_layout = QVBoxLayout(self.tab3)
        self.grp_refine = QGroupBox()
        ref_layout = QVBoxLayout(self.grp_refine)

        # 1. Mở rộng/Thu hẹp (Buffer) - 4 số thập phân + Combo Đơn vị
        lay_buf = QHBoxLayout()
        self.lbl_ref_buf = QLabel()
        self.spin_ref_buf = QDoubleSpinBox()
        self.spin_ref_buf.setRange(-10000, 10000)
        self.spin_ref_buf.setValue(0)
        self.spin_ref_buf.setDecimals(4)  # <-- Cho phép 4 số sau dấu phẩy
        self.combo_buf_unit = QComboBox()
        self.combo_buf_unit.addItems(['Pixels', 'Meters', 'Map Units'])
        lay_buf.addWidget(self.lbl_ref_buf); lay_buf.addWidget(self.spin_ref_buf); lay_buf.addWidget(self.combo_buf_unit)

        # 2. Làm mượt (Simplify) - 4 số thập phân + Combo Đơn vị
        lay_simp = QHBoxLayout()
        self.lbl_ref_simp = QLabel()
        self.spin_ref_simp = QDoubleSpinBox()
        self.spin_ref_simp.setRange(0, 100)
        self.spin_ref_simp.setValue(0) 
        self.spin_ref_simp.setDecimals(4) # <-- Cho phép 4 số sau dấu phẩy
        self.combo_simp_unit = QComboBox()
        self.combo_simp_unit.addItems(['Pixels', 'Map Units'])
        lay_simp.addWidget(self.lbl_ref_simp); lay_simp.addWidget(self.spin_ref_simp); lay_simp.addWidget(self.combo_simp_unit)

        # 3. Bo tròn góc (Smooth)
        lay_smooth = QHBoxLayout()
        self.lbl_ref_smooth = QLabel()
        self.chk_ref_smooth = QCheckBox()
        lay_smooth.addWidget(self.lbl_ref_smooth); lay_smooth.addWidget(self.chk_ref_smooth)

        # 4. Lấp lỗ hổng (Fill holes)
        lay_fill = QHBoxLayout()
        self.lbl_ref_fill = QLabel()
        self.chk_ref_fill = QCheckBox(); self.chk_ref_fill.setChecked(True) 
        lay_fill.addWidget(self.lbl_ref_fill); lay_fill.addWidget(self.chk_ref_fill)

        # 5. Lọc diện tích (Min area) - 4 số thập phân + Combo Đơn vị
        lay_min_area = QHBoxLayout()
        self.lbl_ref_min_area = QLabel()
        self.spin_ref_min_area = QDoubleSpinBox()
        self.spin_ref_min_area.setRange(0, 99999999)
        self.spin_ref_min_area.setValue(0)
        self.spin_ref_min_area.setDecimals(4) # <-- Cho phép 4 số sau dấu phẩy
        self.combo_area_unit = QComboBox()
        self.combo_area_unit.addItems(['Pixels', 'm²'])
        lay_min_area.addWidget(self.lbl_ref_min_area); lay_min_area.addWidget(self.spin_ref_min_area); lay_min_area.addWidget(self.combo_area_unit)

        ref_layout.addLayout(lay_buf); ref_layout.addLayout(lay_simp); ref_layout.addLayout(lay_smooth)
        ref_layout.addLayout(lay_fill); ref_layout.addLayout(lay_min_area)
        
        tab3_layout.addWidget(self.grp_refine); tab3_layout.addStretch()
        self.tabs.addTab(self.tab3, "Settings")
        
        # ================== TAB 4: HISTOGRAM ==================
        self.tab4 = QWidget()
        tab4_layout = QVBoxLayout(self.tab4)
        
        self.split_h = QSplitter(Qt.Vertical)
        h_top = QWidget(); ht_lay = QVBoxLayout(h_top); ht_lay.setContentsMargins(0,0,0,0)
        
        # --- THAY BẰNG ĐOẠN NÀY ---
        self.grp_roi = QGroupBox("1. Dữ liệu Mẫu (ROIs)")
        roi_lay = QVBoxLayout(self.grp_roi)
        
        h_lyr = QHBoxLayout()
        self.cb_roi_layer = QComboBox()
        self.cb_roi_layer.currentIndexChanged.connect(self.update_roi_fields)
        self.cb_roi_field = QComboBox()
        self.cb_roi_field.currentIndexChanged.connect(self.update_class_combos)
        self.lbl_roi_lyr_text = QLabel("Layer Mẫu:")
        self.lbl_roi_fld_text = QLabel("Trường (Field):")
        h_lyr.addWidget(self.lbl_roi_lyr_text); h_lyr.addWidget(self.cb_roi_layer)
        h_lyr.addWidget(self.lbl_roi_fld_text); h_lyr.addWidget(self.cb_roi_field)

        # h_lyr.addWidget(QLabel("Layer Mẫu:")); h_lyr.addWidget(self.cb_roi_layer)
        # h_lyr.addWidget(QLabel("Trường (Field):")); h_lyr.addWidget(self.cb_roi_field)
        roi_lay.addLayout(h_lyr)

        h_c = QHBoxLayout()
        self.lbl_roi_cls = QLabel("Hoặc Vẽ mới (Lớp):"); self.in_roi_cls = QLineEdit('Water')
        h_c.addWidget(self.lbl_roi_cls); h_c.addWidget(self.in_roi_cls); roi_lay.addLayout(h_c)
        
        self.btn_roi_draw = QPushButton("Vẽ Polygon (Chuột phải chốt)")
        self.btn_roi_draw.setStyleSheet("background:#2196F3; color:white;")
        self.polygon_tool = PolygonDrawTool(self.canvas, self.on_polygon_drawn)
        self.btn_roi_draw.clicked.connect(lambda: self.canvas.setMapTool(self.polygon_tool))
        roi_lay.addWidget(self.btn_roi_draw); ht_lay.addWidget(self.grp_roi)

        self.grp_hist = QGroupBox("2. Phân tích Tách biệt")
        gh_lay = QVBoxLayout(self.grp_hist)
        self.tree_hist = QTreeWidget(); self.tree_hist.setHeaderHidden(True); self.tree_hist.setMaximumHeight(150)
        # gh_lay.addWidget(QLabel("Chọn Bands phân tích:")); gh_lay.addWidget(self.tree_hist)
        self.lbl_hist_b = QLabel("Chọn Bands phân tích:")
        gh_lay.addWidget(self.lbl_hist_b); gh_lay.addWidget(self.tree_hist)

        h_cb = QHBoxLayout()
        self.cb_c1 = QComboBox(); self.cb_c2 = QComboBox()
        # h_cb.addWidget(QLabel("Lớp A (Target):")); h_cb.addWidget(self.cb_c1)
        # h_cb.addWidget(QLabel("So với:")); h_cb.addWidget(self.cb_c2)
        self.lbl_hist_c1 = QLabel("Lớp A (Target):")
        self.lbl_hist_c2 = QLabel("So với:")
        h_cb.addWidget(self.lbl_hist_c1); h_cb.addWidget(self.cb_c1)
        h_cb.addWidget(self.lbl_hist_c2); h_cb.addWidget(self.cb_c2)

        gh_lay.addLayout(h_cb)
        
        self.btn_hist_run = QPushButton("TÍNH TOÁN & VẼ HISTOGRAM")
        self.btn_hist_run.setStyleSheet("background:#9C27B0; color:white; font-weight:bold; padding:5px;")
        self.btn_hist_run.clicked.connect(self.run_histogram)
        gh_lay.addWidget(self.btn_hist_run); ht_lay.addWidget(self.grp_hist)
        self.split_h.addWidget(h_top)
        
        self.sa_h = QScrollArea(); self.sa_h.setWidgetResizable(True)
        self.hw = QWidget(); self.hl = QVBoxLayout(self.hw); self.hl.addStretch()
        self.sa_h.setWidget(self.hw); self.split_h.addWidget(self.sa_h)
        self.split_h.setSizes([300, 500])
        tab4_layout.addWidget(self.split_h)
        
        self.tabs.addTab(self.tab4, "Tách biệt (Hist)")

        # self.setWidget(self.main_widget)
        # --- THÊM SCROLL AREA CHO TOÀN BỘ PLUGIN (SỬA Ở ĐÂY) ---
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True) # Cho phép nội dung co giãn theo
        scroll_area.setWidget(self.main_widget) # Đưa toàn bộ giao diện vào vùng cuộn
        scroll_area.setFrameShape(QFrame.NoFrame) # Bỏ đường viền của scroll area cho đẹp
        
        self.setWidget(scroll_area) # Đặt v

    # ==========================================
    # 5. KHỞI TẠO LAYER & CẬP NHẬT UI
    # ==========================================

    def init_layers(self):
        crs = self.canvas.mapSettings().destinationCrs().authid()
        
        # 1. Layer Điểm (Tái sử dụng nếu có)
        pts = QgsProject.instance().mapLayersByName("OBIA_Sample_Points")
        if pts:
            self.pt_layer = pts[0]
        else:
            self.pt_layer = QgsVectorLayer(f"Point?crs={crs}", "OBIA_Sample_Points", "memory")
            self.pt_layer.dataProvider().addAttributes([QgsField("Type", QVariant.Int)])
            self.pt_layer.updateFields()
            c1 = QgsRendererCategory(1, QgsSymbol.defaultSymbol(self.pt_layer.geometryType()), "Obj (+)")
            c1.symbol().setColor(Qt.green)
            c0 = QgsRendererCategory(0, QgsSymbol.defaultSymbol(self.pt_layer.geometryType()), "Bg (-)")
            c0.symbol().setColor(Qt.red)
            self.pt_layer.setRenderer(QgsCategorizedSymbolRenderer("Type", [c1, c0]))
            QgsProject.instance().addMapLayer(self.pt_layer)

        # 2. Layer Line (Tái sử dụng nếu có)
        lines = QgsProject.instance().mapLayersByName("OBIA_Profile_Lines")
        if lines:
            self.line_layer = lines[0]
        else:
            self.line_layer = QgsVectorLayer(f"LineString?crs={crs}", "OBIA_Profile_Lines", "memory")
            self.line_layer.dataProvider().addAttributes([QgsField("ID", QVariant.Int), QgsField("Length_m", QVariant.Double)])
            self.line_layer.updateFields()
            sym = QgsSymbol.defaultSymbol(self.line_layer.geometryType())
            sym.setColor(Qt.blue); sym.setWidth(1.0)
            self.line_layer.renderer().setSymbol(sym)
            QgsProject.instance().addMapLayer(self.line_layer)

        # 3. Layer ROI Polygon (Tái sử dụng nếu có)
        rois = QgsProject.instance().mapLayersByName("OBIA_ROI_Samples")
        if rois:
            self.roi_layer = rois[0]
        else:
            self.roi_layer = QgsVectorLayer(f"Polygon?crs={crs}", "OBIA_ROI_Samples", "memory")
            self.roi_layer.dataProvider().addAttributes([QgsField("Class", QVariant.String)])
            self.roi_layer.updateFields()
            QgsProject.instance().addMapLayer(self.roi_layer)

    # def init_layers(self):
    #     crs = self.canvas.mapSettings().destinationCrs().authid()
        
    #     # 1. Layer Điểm (Tái sử dụng nếu có)
    #     pts = QgsProject.instance().mapLayersByName("OBIA_Sample_Points")
    #     if pts:
    #         self.pt_layer = pts[0]
    #     else:
    #         self.pt_layer = QgsVectorLayer(f"Point?crs={crs}", "OBIA_Sample_Points", "memory")
    #         self.pt_layer.dataProvider().addAttributes([QgsField("Type", QVariant.Int)])
    #         self.pt_layer.updateFields()
    #         c1 = QgsRendererCategory(1, QgsSymbol.defaultSymbol(self.pt_layer.geometryType()), "Obj (+)")
    #         c1.symbol().setColor(Qt.green)
    #         c0 = QgsRendererCategory(0, QgsSymbol.defaultSymbol(self.pt_layer.geometryType()), "Bg (-)")
    #         c0.symbol().setColor(Qt.red)
    #         self.pt_layer.setRenderer(QgsCategorizedSymbolRenderer("Type", [c1, c0]))
    #         QgsProject.instance().addMapLayer(self.pt_layer)

    #     # 2. Layer Line (Tái sử dụng nếu có)
    #     lines = QgsProject.instance().mapLayersByName("OBIA_Profile_Lines")
    #     if lines:
    #         self.line_layer = lines[0]
    #     else:
    #         self.line_layer = QgsVectorLayer(f"LineString?crs={crs}", "OBIA_Profile_Lines", "memory")
    #         self.line_layer.dataProvider().addAttributes([QgsField("ID", QVariant.Int), QgsField("Length_m", QVariant.Double)])
    #         self.line_layer.updateFields()
    #         sym = QgsSymbol.defaultSymbol(self.line_layer.geometryType())
    #         sym.setColor(Qt.blue); sym.setWidth(1.0)
    #         self.line_layer.renderer().setSymbol(sym)
    #         QgsProject.instance().addMapLayer(self.line_layer)

    #     # 3. Layer ROI Polygon (Tái sử dụng nếu có)
    #     rois = QgsProject.instance().mapLayersByName("OBIA_ROI_Samples")
    #     if rois:
    #         self.roi_layer = rois[0]
    #     else:
    #         self.roi_layer = QgsVectorLayer(f"Polygon?crs={crs}", "OBIA_ROI_Samples", "memory")
    #         self.roi_layer.dataProvider().addAttributes([QgsField("Class", QVariant.String)])
    #         self.roi_layer.updateFields()
    #         QgsProject.instance().addMapLayer(self.roi_layer)

    def update_ui_texts(self):
        t = LANG_DICT[self.current_lang]
        
        self.setWindowTitle(t['dock_title'])
        self.tabs.setTabText(0, t['tab_main'])
        self.tabs.setTabText(1, t['tab_tools'])
        self.tabs.setTabText(2, t['tab_settings'])
        if self.tabs.count() > 3:
            self.tabs.setTabText(3, t.get('tab_hist', 'Tách biệt (Hist)'))
            
        
        self.lbl_tree.setText(t['lbl_tree'])
        self.btn_refresh.setText(t['btn_refresh'])
        self.lbl_thresh.setText(t['lbl_thresh'])
        self.lbl_te.setText(t['lbl_thresh_e'])
        self.lbl_tc.setText(t['lbl_thresh_c'])
        self.lbl_mode.setText(t['lbl_mode'])
        self.r_pos.setText(t['mode_pos'])
        self.r_neg.setText(t['mode_neg'])
        self.btn_pk.setText(t['btn_pick'])
        self.chk_pts.setText(t['chk_show_pts'])
        self.btn_cl.setText(t['btn_clear'])
        
        self.lbl_out.setText(t['lbl_output'])
        self.lbl_l.setText(t['lbl_layer'])
        self.lbl_c.setText(t['lbl_class'])
        self.lbl_v.setText(t['lbl_val'])
        self.chk_id.setText(t['chk_id'])
        self.chk_area.setText(t['chk_area'])
        self.btn_run.setText(t['btn_run'])
        
        self.grp_ras.setTitle(t['grp_rasters'])
        self.chk_oe.setText(t['chk_out_euclid'])
        self.chk_oc.setText(t['chk_out_cosine'])
        
        self.grp_pro.setTitle(t['grp_profile'])
        self.lbl_pb.setText(t['lbl_prof_bands'])
        self.btn_pro_d.setText(t['btn_prof_draw'])
        self.btn_pro_s.setText(t['btn_prof_sel'])
        self.btn_pro_cl_line.setText(t['btn_prof_cl_line'])
        self.btn_pro_gen.setText(t['btn_prof_gen'])
        self.btn_pro_c.setText(t['btn_prof_clear'])
        self.lbl_cw.setText(t['lbl_cw'])
        self.lbl_ch.setText(t['lbl_ch'])

        # Refine UI texts
        self.tabs.setTabText(2, t['tab_settings'])
        self.grp_refine.setTitle(t['grp_refine'])
        self.lbl_ref_simp.setText(t['lbl_ref_simp'])
        self.lbl_ref_smooth.setText(t['lbl_ref_smooth'])
        self.lbl_ref_buf.setText(t['lbl_ref_buf'])
        self.lbl_ref_fill.setText(t['lbl_ref_fill'])
        self.lbl_ref_min_area.setText(t['lbl_ref_min_area'])

        # --- ÉP NGÔN NGỮ CHO TAB HISTOGRAM MÀ KHÔNG CẦN TỪ ĐIỂN ---
        if hasattr(self, 'lbl_roi_lyr_text'):
            if self.current_lang == 'EN':
                self.lbl_roi_lyr_text.setText('ROI Layer:')
                self.lbl_roi_fld_text.setText('Field:')
                self.lbl_roi_cls.setText('Or Draw New (Class):')
                self.grp_roi.setTitle('1. Sample Data (ROIs)')
                self.grp_hist.setTitle('2. Separability Analysis')
                self.lbl_hist_b.setText('Select Bands:')
                self.lbl_hist_c1.setText('Class A (Target):')
                self.lbl_hist_c2.setText('Compare with:')
                self.btn_hist_run.setText('CALCULATE & PLOT')
                self.btn_roi_draw.setText('Draw Polygon (Right-click finish)')
            elif self.current_lang == 'RU':
                self.lbl_roi_lyr_text.setText('Слой ROI:')
                self.lbl_roi_fld_text.setText('Поле:')
                self.lbl_roi_cls.setText('Нарисовать класс:')
                self.grp_roi.setTitle('1. Данные выборки (ROIs)')
                self.grp_hist.setTitle('2. Анализ разделимости')
                self.lbl_hist_b.setText('Каналы:')
                self.lbl_hist_c1.setText('Класс A (Цель):')
                self.lbl_hist_c2.setText('Сравнить с:')
                self.btn_hist_run.setText('АНАЛИЗ И ГРАФИК')
                self.btn_roi_draw.setText('Рисовать Polygon (ПКМ завершить)')
            else:
                self.lbl_roi_lyr_text.setText('Layer Mẫu:')
                self.lbl_roi_fld_text.setText('Trường (Field):')
                self.lbl_roi_cls.setText('Hoặc Vẽ mới (Lớp):')
                self.grp_roi.setTitle('1. Dữ liệu Mẫu (ROIs)')
                self.grp_hist.setTitle('2. Phân tích Tách biệt')
                self.lbl_hist_b.setText('Chọn Bands phân tích:')
                self.lbl_hist_c1.setText('Lớp A (Target):')
                self.lbl_hist_c2.setText('So với:')
                self.btn_hist_run.setText('TÍNH TOÁN & VẼ HISTOGRAM')
                self.btn_roi_draw.setText('Vẽ Polygon (Chuột phải chốt)')

    def populate_layers(self):
        self.tree_layers.clear()
        self.tree_prof.clear()
        self.tree_hist.clear() # Xóa dữ liệu cũ của tab Histogram
        
        for layer in QgsProject.instance().mapLayers().values():
            if isinstance(layer, QgsRasterLayer):
                p1 = QTreeWidgetItem(self.tree_layers)
                p1.setText(0, layer.name())
                p1.setData(0, Qt.UserRole, layer.source())
                
                p2 = QTreeWidgetItem(self.tree_prof)
                p2.setText(0, layer.name())
                p2.setData(0, Qt.UserRole, layer.id())
                
                # Tạo node cha cho tab Histogram
                p3 = QTreeWidgetItem(self.tree_hist)
                p3.setText(0, layer.name())
                p3.setData(0, Qt.UserRole, layer.id())
                
                for i in range(1, layer.bandCount() + 1):
                    c1 = QTreeWidgetItem(p1)
                    c1.setText(0, f"Band {i}"); c1.setData(0, Qt.UserRole, i); c1.setFlags(c1.flags() | Qt.ItemIsUserCheckable); c1.setCheckState(0, Qt.Unchecked)
                    
                    c2 = QTreeWidgetItem(p2)
                    c2.setText(0, f"Band {i}"); c2.setData(0, Qt.UserRole, i); c2.setFlags(c2.flags() | Qt.ItemIsUserCheckable); c2.setCheckState(0, Qt.Unchecked)
                    
                    # Tạo node con (Band) cho tab Histogram
                    c3 = QTreeWidgetItem(p3)
                    c3.setText(0, f"Band {i}"); c3.setData(0, Qt.UserRole, i); c3.setFlags(c3.flags() | Qt.ItemIsUserCheckable); c3.setCheckState(0, Qt.Unchecked)
                    
        self.tree_layers.expandAll()
        self.tree_prof.expandAll()
        self.tree_hist.expandAll() # Mở rộng danh sách tab Histogram

        # --- DÁN VÀO CUỐI HÀM populate_layers(self) ---
        current_roi = self.cb_roi_layer.currentData()
        self.cb_roi_layer.blockSignals(True); self.cb_roi_layer.clear()
        
        for layer in QgsProject.instance().mapLayers().values():
            if isinstance(layer, QgsVectorLayer) and layer.geometryType() == QgsWkbTypes.PolygonGeometry:
                self.cb_roi_layer.addItem(layer.name(), layer.id())
            if hasattr(self, 'cb_t1_lyr'): self.cb_t1_lyr.addItem(layer.name(), layer.id())
                
        idx = self.cb_roi_layer.findData(current_roi)
        if idx >= 0: self.cb_roi_layer.setCurrentIndex(idx)
        elif self.cb_roi_layer.count() > 0:
            idx_def = self.cb_roi_layer.findText(self.roi_layer.name())
            self.cb_roi_layer.setCurrentIndex(idx_def if idx_def >= 0 else 0)
        self.cb_roi_layer.blockSignals(False)
        self.update_roi_fields()

    def change_language(self):
        self.current_lang = self.combo_lang.currentText()
        self.update_ui_texts()

    # ==========================================
    # 6. LOGIC LẤY MẪU VÀ VẼ PROFILE
    # ==========================================
    def activate_pt_tool(self): 
        self.canvas.setMapTool(self.point_tool)
        
    def toggle_pts(self): 
        QgsProject.instance().layerTreeRoot().findLayer(self.pt_layer.id()).setItemVisibilityChecked(self.chk_pts.isChecked())

    def clear_points(self):
        self.pos_points.clear(); self.neg_points.clear(); self.lst_pts.clear()
        self.pt_layer.dataProvider().deleteFeatures([f.id() for f in self.pt_layer.getFeatures()])
        self.pt_layer.triggerRepaint()

    def add_point(self, p):
        is_p = self.r_pos.isChecked()
        if is_p:
            self.pos_points.append(p)
        else:
            self.neg_points.append(p)
            
        self.lst_pts.addItem(f"[{'+' if is_p else '-'}] {p.x():.2f}, {p.y():.2f}")
        
        f = QgsFeature()
        f.setGeometry(QgsGeometry.fromPointXY(p))
        f.setAttributes([1 if is_p else 0])
        self.pt_layer.dataProvider().addFeatures([f])
        self.pt_layer.triggerRepaint()

    def activate_prof_tool(self): 
        self.canvas.setMapTool(self.profile_tool)

    def clear_profile_line(self):
        self.profile_tool.clear_band()
        self.current_profile_line = None

    def clear_all_charts(self):
        while self.charts_layout.count() > 1: # Chừa lại stretch
            item = self.charts_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def on_profile_drawn(self, pt1, pt2):
        self.current_profile_line = (pt1, pt2)
        
        geom = QgsGeometry.fromPolylineXY([pt1, pt2])
        da = QgsDistanceArea()
        da.setSourceCrs(self.canvas.mapSettings().destinationCrs(), QgsProject.instance().transformContext())
        da.setEllipsoid(QgsProject.instance().ellipsoid())
        real_length = da.measureLine(pt1, pt2)
        
        f = QgsFeature()
        f.setGeometry(geom)
        f.setAttributes([self.line_layer.featureCount() + 1, real_length])
        self.line_layer.dataProvider().addFeatures([f])
        self.line_layer.triggerRepaint()

    def use_selected_line(self):
        feats = self.line_layer.selectedFeatures()
        if not feats: return
            
        geom = feats[0].geometry()
        if geom.type() == QgsWkbTypes.LineGeometry:
            poly = geom.asPolyline()
            if len(poly) >= 2:
                self.current_profile_line = (poly[0], poly[-1])

    def generate_chart(self):
        if not self.current_profile_line: return

        try:
            pt1, pt2 = self.current_profile_line
            selected_bands = []
            for i in range(self.tree_prof.topLevelItemCount()):
                p = self.tree_prof.topLevelItem(i)
                layer = QgsProject.instance().mapLayer(p.data(0, Qt.UserRole))
                if not layer: continue
                for j in range(p.childCount()):
                    c = p.child(j)
                    if c.checkState(0) == Qt.Checked:
                        selected_bands.append({'layer': layer, 'name': f"{layer.name()[:10]}_B{c.data(0, Qt.UserRole)}", 'band': c.data(0, Qt.UserRole)})
                        
            if not selected_bands: return

            da = QgsDistanceArea()
            da.setSourceCrs(self.canvas.mapSettings().destinationCrs(), QgsProject.instance().transformContext())
            da.setEllipsoid(QgsProject.instance().ellipsoid())
            real_length = da.measureLine(pt1, pt2)

            pts = 80
            xs = np.linspace(pt1.x(), pt2.x(), pts); ys = np.linspace(pt1.y(), pt2.y(), pts)
            dists = np.linspace(0, real_length, pts)

            map_crs = self.canvas.mapSettings().destinationCrs()
            profile_data = []

            for idx, item in enumerate(selected_bands):
                l = item['layer']
                xf = QgsCoordinateTransform(map_crs, l.crs(), QgsProject.instance().transformContext())
                prov = l.dataProvider()
                data_arr = []
                
                for i in range(pts):
                    pt_l = xf.transform(QgsPointXY(xs[i], ys[i]))
                    res = prov.identify(pt_l, QgsRaster.IdentifyFormatValue).results()
                    v = res.get(item['band'], np.nan) if res else np.nan
                    
                    try:
                        if v is None: v = np.nan
                        elif isinstance(v, (list, tuple, np.ndarray)): v = v[0] if len(v) > 0 else np.nan
                        val_float = float(v)
                    except: val_float = np.nan
                    data_arr.append(val_float)
                        
                profile_data.append({'name': item['name'], 'data': data_arr, 'color': self.colors[idx % len(self.colors)]})

            c_w, c_h = self.spin_cw.value(), self.spin_ch.value()
            txt = LANG_DICT[self.current_lang]
            chart = ProfileChartWidget(f"Analysis Chart (L={real_length:.1f}m)", dists, profile_data, self.colors, chart_w=c_w, chart_h=c_h, txt=txt)
            self.charts_layout.insertWidget(0, chart) 
            
        except Exception as e:
            print(f"Lỗi tạo đồ thị: {e}")

    # ==========================================
    # 7. TRÍCH XUẤT OBIA & TÍNH NĂNG REFINE
    # ==========================================
    def get_numpy_type(self, gdal_type):
        mapping = {gdal.GDT_Byte: np.uint8, gdal.GDT_UInt16: np.uint16, 
                   gdal.GDT_Int16: np.int16, gdal.GDT_Float32: np.float32, gdal.GDT_Float64: np.float64}
        return mapping.get(gdal_type, np.float32)

    # Hàm lọc Vòng ngoài cùng (Loại bỏ lỗ hổng bên trong Geometry)
    def _fill_geom_holes(self, geom):
        if geom.isMultipart():
            parts = geom.asMultiPolygon()
            new_parts = []
            for part in parts:
                if part and len(part) > 0: new_parts.append([part[0]])
            return QgsGeometry.fromMultiPolygonXY(new_parts)
        else:
            poly = geom.asPolygon()
            if poly and len(poly) > 0: return QgsGeometry.fromPolygonXY([poly[0]])
            return geom
        
    def run_extraction(self):
        txt = LANG_DICT[self.current_lang]
        if not self.pos_points:
            print(txt['msg_err_pos']); return
        
        selected_inputs = []
        for i in range(self.tree_layers.topLevelItemCount()):
            p = self.tree_layers.topLevelItem(i); path = p.data(0, Qt.UserRole)
            for j in range(p.childCount()):
                c = p.child(j)
                if c.checkState(0) == Qt.Checked: selected_inputs.append((path, c.data(0, Qt.UserRole)))
        if not selected_inputs:
            print(txt['msg_err_input']); return

        try:
            map_crs = self.canvas.mapSettings().destinationCrs()
            rects, layer_info = [], []
            
            for path, _ in selected_inputs:
                ds = gdal.Open(path); gt = ds.GetGeoTransform(); w, h = ds.RasterXSize, ds.RasterYSize
                src_crs = qgis.core.QgsCoordinateReferenceSystem(ds.GetProjection())
                xf = QgsCoordinateTransform(src_crs, map_crs, QgsProject.instance().transformContext())
                geom = QgsGeometry.fromRect(QgsRectangle(gt[0], gt[3]+h*gt[5], gt[0]+w*gt[1], gt[3]))
                geom.transform(xf); bbox = geom.boundingBox()
                rects.append(bbox); layer_info.append((w, h, bbox)); ds = None
            
            inter = rects[0]
            for r in rects[1:]: inter = inter.intersect(r)
            if inter.isEmpty(): return
            
            bounds = [inter.xMinimum(), inter.yMinimum(), inter.xMaximum(), inter.yMaximum()]
            w_out, h_out = 10, 10
            for w, h, bbox in layer_info:
                if bbox.width()>0 and bbox.height()>0:
                    w_ratio, h_ratio = inter.width()/bbox.width(), inter.height()/bbox.height()
                    pixel_w, pixel_h = int(w*w_ratio), int(h*h_ratio)
                    w_out, h_out = max(w_out, pixel_w), max(h_out, pixel_h)

            num_bands = len(selected_inputs)
            target_img = np.zeros((h_out, w_out, num_bands), dtype=np.float32)
            img_gt = None
            
            for i, (path, b_idx) in enumerate(selected_inputs):
                ds_w = gdal.Warp('', path, options=gdal.WarpOptions(format='MEM', outputBounds=bounds, width=w_out, height=h_out, dstSRS=map_crs.toWkt(), srcBands=[b_idx]))
                if ds_w is None: continue
                if img_gt is None: img_gt = ds_w.GetGeoTransform()
                band = ds_w.GetRasterBand(1)
                np_type = self.get_numpy_type(band.DataType)
                raw = band.ReadRaster(0, 0, w_out, h_out)
                target_img[:, :, i] = np.frombuffer(raw, dtype=np_type).reshape((h_out, w_out)).astype(np.float32)
                ds_w = None
            
            target_img = np.nan_to_num(target_img)
            if target_img.max() > 1.0: target_img = target_img / target_img.max()

            # ... TÌM ĐOẠN NÀY ...
            # def extract_colors(pts):
            #     cols = []
            #     for p in pts: ...
            # p_cols = extract_colors(self.pos_points)
            # n_cols = extract_colors(self.neg_points)
            # if not p_cols: return
            
            # --- VÀ THAY TOÀN BỘ BẰNG ĐOẠN NÀY ---
            def extract_colors(pts):
                cols = []
                for p in pts:
                    col, row = int((p.x()-img_gt[0])/img_gt[1]), int((p.y()-img_gt[3])/img_gt[5])
                    if 0<=row<h_out and 0<=col<w_out: cols.append(target_img[row, col, :])
                return cols

            p_cols, n_cols = [], []
            
            if hasattr(self, 'r_src_layer') and self.r_src_layer.isChecked():
                # LẤY MẪU TỪ LAYER POLYGON (ROI)
                layer_id = self.cb_t1_lyr.currentData()
                field_name = self.cb_t1_fld.currentText()
                c_pos = self.cb_t1_pos.currentText()
                c_neg = self.cb_t1_neg.currentText()
                roi_lyr = QgsProject.instance().mapLayer(layer_id) if layer_id else None
                
                if roi_lyr:
                    g_pos, g_neg = QgsGeometry(), QgsGeometry()
                    for f in roi_lyr.getFeatures():
                        val = str(f.attribute(field_name))
                        if val == c_pos: g_pos = g_pos.combine(f.geometry()) if not g_pos.isEmpty() else f.geometry()
                        elif val == c_neg: g_neg = g_neg.combine(f.geometry()) if not g_neg.isEmpty() else f.geometry()
                    
                    class MockLyr:
                        def __init__(self, s): self.s = s
                        def source(self): return self.s
                        
                    sb = [{'layer': MockLyr(p), 'b_idx': b} for p, b in selected_inputs]
                    
                    if not g_pos.isEmpty():
                        p_data = self.extract_pixels(g_pos, sb, map_crs)
                        if p_data and len(p_data[0])>0: p_cols = np.array(p_data).T.tolist()
                    if not g_neg.isEmpty() and c_neg != "[Không dùng nền]":
                        n_data = self.extract_pixels(g_neg, sb, map_crs)
                        if n_data and len(n_data[0])>0: n_cols = np.array(n_data).T.tolist()
            else:
                # LẤY MẪU TỪ CHUỘT CLICK
                p_cols = extract_colors(self.pos_points)
                n_cols = extract_colors(self.neg_points)

            if not p_cols: 
                print("Lỗi: Không có pixel Mẫu (+) nào hợp lệ!"); return
            # --------------------------------------------------

            # def extract_colors(pts):
            #     cols = []
            #     for p in pts:
            #         col, row = int((p.x()-img_gt[0])/img_gt[1]), int((p.y()-img_gt[3])/img_gt[5])
            #         if 0<=row<h_out and 0<=col<w_out: cols.append(target_img[row, col, :])
            #     return cols

            # p_cols = extract_colors(self.pos_points)
            # n_cols = extract_colors(self.neg_points)
            # if not p_cols: return
                
            m_pos = np.mean(p_cols, axis=0)
            m_neg = np.mean(n_cols, axis=0) if n_cols else None
            img_2d = target_img.reshape(-1, num_bands)
            
            de = np.linalg.norm(img_2d - m_pos, axis=1)
            norm_img, norm_pos = np.linalg.norm(img_2d, axis=1), np.linalg.norm(m_pos)
            sc = np.zeros(img_2d.shape[0])
            valid = (norm_img!=0) & (norm_pos!=0)
            sc[valid] = np.dot(img_2d[valid], m_pos) / (norm_img[valid] * norm_pos)
            dc = 1 - sc
            
            mask = (de <= self.thresh_e.value()) & (dc <= self.thresh_c.value())
            if m_neg is not None:
                de_n = np.linalg.norm(img_2d - m_neg, axis=1)
                norm_neg = np.linalg.norm(m_neg)
                sc_n = np.zeros(img_2d.shape[0])
                valid_n = (norm_img!=0) & (norm_neg!=0)
                sc_n[valid_n] = np.dot(img_2d[valid_n], m_neg) / (norm_img[valid_n] * norm_neg)
                dc_n = 1 - sc_n
                mask &= (de < de_n) & (dc < dc_n)

            # ==========================================
            # Xuất Raster (Đã tích hợp chống trùng tên)
            # ==========================================
            ln = self.in_layer.text()
            
            if self.chk_oe.isChecked():
                # Tạo tên tự động cho Euclid
                name_e = f"{ln}_Euclid"
                count_e = 1
                while QgsProject.instance().mapLayersByName(name_e):
                    name_e = f"{ln}_Euclid({count_e})"
                    count_e += 1
                    
                path_e = f"/vsimem/e_{uuid.uuid4().hex}.tif"
                ds_e = gdal.GetDriverByName('GTiff').Create(path_e, w_out, h_out, 1, gdal.GDT_Float32)
                ds_e.SetGeoTransform(img_gt); ds_e.SetProjection(map_crs.toWkt())
                ds_e.GetRasterBand(1).WriteRaster(0, 0, w_out, h_out, de.reshape(h_out, w_out).astype(np.float32).tobytes())
                ds_e.FlushCache(); ds_e = None
                QgsProject.instance().addMapLayer(QgsRasterLayer(path_e, name_e))
            
            if self.chk_oc.isChecked():
                # Tạo tên tự động cho Cosine
                name_c = f"{ln}_Cosine"
                count_c = 1
                while QgsProject.instance().mapLayersByName(name_c):
                    name_c = f"{ln}_Cosine({count_c})"
                    count_c += 1
                    
                path_c = f"/vsimem/c_{uuid.uuid4().hex}.tif"
                ds_c = gdal.GetDriverByName('GTiff').Create(path_c, w_out, h_out, 1, gdal.GDT_Float32)
                ds_c.SetGeoTransform(img_gt); ds_c.SetProjection(map_crs.toWkt())
                ds_c.GetRasterBand(1).WriteRaster(0, 0, w_out, h_out, dc.reshape(h_out, w_out).astype(np.float32).tobytes())
                ds_c.FlushCache(); ds_c = None
                QgsProject.instance().addMapLayer(QgsRasterLayer(path_c, name_c))

            # Chuyển đổi và Vector hóa
            m_2d = mask.reshape(h_out, w_out).astype(np.uint8)
            if m_2d.sum() == 0: return
            
            v_ds = ogr.GetDriverByName('Memory').CreateDataSource('out')
            v_lyr = v_ds.CreateLayer('p', srs=None); v_lyr.CreateField(ogr.FieldDefn("DN", ogr.OFTInteger))
            
            tmp_ds = gdal.GetDriverByName('MEM').Create('', w_out, h_out, 1, gdal.GDT_Byte)
            tmp_ds.SetGeoTransform(img_gt); tmp_ds.SetProjection(map_crs.toWkt())
            tmp_ds.GetRasterBand(1).WriteRaster(0, 0, w_out, h_out, m_2d.tobytes())
            gdal.Polygonize(tmp_ds.GetRasterBand(1), tmp_ds.GetRasterBand(1), v_lyr, 0, [], callback=None)
            
            wkts = []
            for f in v_lyr:
                if f.GetField("DN")==1: wkts.append(f.GetGeometryRef().ExportToWkt())
            # Lấy kích thước pixel thực tế trên bản đồ
            px_size_x = abs(img_gt[1])
            px_size_y = abs(img_gt[5])
            
            # Đẩy px_size_x, px_size_y sang hàm tạo vector
            self.create_vector_layer(wkts, map_crs, px_size_x, px_size_y, txt)

            # --- DÁN THÊM ĐOẠN CODE NÀY VÀO TRƯỚC except: ---
            if hasattr(self, 'chk_out_mask') and self.chk_out_mask.isChecked():
                from qgis.core import QgsSettings
                import os
                settings = QgsSettings()
                last_dir = settings.value("ColorSelect/last_dir", "")
                default_path = os.path.join(last_dir, ln + "_Mask.tif")
                
                path, _ = QFileDialog.getSaveFileName(self, "Lưu Raster Mask (.tif)", default_path, "TIFF Files (*.tif)")
                if path:
                    settings.setValue("ColorSelect/last_dir", os.path.dirname(path))
                    ds_m = gdal.GetDriverByName('GTiff').Create(path, w_out, h_out, 1, gdal.GDT_Byte)
                    ds_m.SetGeoTransform(img_gt); ds_m.SetProjection(map_crs.toWkt())
                    ds_m.GetRasterBand(1).WriteRaster(0, 0, w_out, h_out, m_2d.tobytes())
                    ds_m.FlushCache(); ds_m = None
                    QgsProject.instance().addMapLayer(QgsRasterLayer(path, ln + "_Mask"))
                    print(f"Đã lưu thành công Mask Raster tại: {path}")

        except Exception as e: print(f"Lỗi: {e}")

    def create_vector_layer(self, wkts, crs, px_size_x, px_size_y, txt):
        ln, cname, cval = self.in_layer.text(), self.in_class.text(), self.in_val.text()
        base_name = ln; counter = 1
        while QgsProject.instance().mapLayersByName(ln):
            ln = f"{base_name}({counter})"; counter += 1

        lyr = QgsVectorLayer(f"Polygon?crs={crs.authid()}", ln, "memory")
        pr = lyr.dataProvider()
        
        flds = []
        if self.chk_id.isChecked(): flds.append(QgsField("ID", QVariant.Int))
        flds.append(QgsField("Class", QVariant.String)); flds.append(QgsField("Value", QVariant.Int))
        if self.chk_area.isChecked(): flds.append(QgsField("Area_m2", QVariant.Double))
        pr.addAttributes(flds); lyr.updateFields()

        da = QgsDistanceArea(); da.setSourceCrs(crs, QgsProject.instance().transformContext()); da.setEllipsoid(QgsProject.instance().ellipsoid())

        # ========================================================
        # ĐỌC CÀI ĐẶT REFINE & CHUYỂN ĐỔI ĐƠN VỊ
        # ========================================================
        buf_val_raw = self.spin_ref_buf.value()
        buf_unit = self.combo_buf_unit.currentText()
        simp_val_raw = self.spin_ref_simp.value()
        simp_unit = self.combo_simp_unit.currentText()
        min_area_val_raw = self.spin_ref_min_area.value()
        area_unit = self.combo_area_unit.currentText()
        
        do_smooth = self.chk_ref_smooth.isChecked()
        do_fill = self.chk_ref_fill.isChecked()
        
        # 1. Chuyển đổi Buffer về Map Units
        actual_buf = buf_val_raw
        if buf_unit == 'Pixels':
            actual_buf = buf_val_raw * px_size_x
        elif buf_unit == 'Meters':
            if crs.isGeographic():
                actual_buf = buf_val_raw / 111319.49 # Ước lượng 1 độ ~ 111.3km
            else:
                actual_buf = buf_val_raw

        # 2. Chuyển đổi Simplify về Map Units
        actual_simp = simp_val_raw
        if simp_unit == 'Pixels':
            actual_simp = simp_val_raw * px_size_x
            
        px_area = px_size_x * px_size_y

        feats = []; valid_count = 0
        
        for w in wkts:
            g = QgsGeometry.fromWkt(w)
            
            # --- ÁP DỤNG THUẬT TOÁN HÌNH HỌC ---
            if do_fill: g = self._fill_geom_holes(g)
            if actual_buf != 0: g = g.buffer(actual_buf, 5) 
            if actual_simp > 0: g = g.simplify(actual_simp)
            if do_smooth: g = g.smooth(1, 0.25) 

            if g.isEmpty() or not g.isGeosValid():
                continue

            # --- LỌC DIỆN TÍCH ---
            area_m2 = da.measureArea(g)
            if area_unit == 'Pixels':
                area_in_pixels = g.area() / px_area
                if min_area_val_raw > 0 and area_in_pixels < min_area_val_raw: continue
            else:
                if min_area_val_raw > 0 and area_m2 < min_area_val_raw: continue

            # --- TẠO FEATURE ---
            f = QgsFeature()
            f.setGeometry(g)
            
            valid_count += 1
            attrs = []
            if self.chk_id.isChecked(): attrs.append(valid_count)
            attrs.append(cname)
            try: attrs.append(int(cval))
            except: attrs.append(0)
            if self.chk_area.isChecked(): attrs.append(area_m2)
            
            f.setAttributes(attrs)
            feats.append(f)
            
        pr.addFeatures(feats)
        lyr.updateExtents()
        QgsProject.instance().addMapLayer(lyr)
        print(f"{txt.get('msg_success', 'Tạo Layer thành công')}: {ln}")

    # ==========================================
    #  CÁC HÀM XỬ LÝ HISTOGRAM VÀ ROI

    def on_polygon_drawn(self, pts):
        cname = self.in_roi_cls.text()
        layer_id = self.cb_roi_layer.currentData()
        
        # Xác định layer đang được chọn trên Combobox
        active_layer = QgsProject.instance().mapLayer(layer_id) if layer_id else self.roi_layer
        
        if not active_layer: 
            return
            
        geom = QgsGeometry.fromPolygonXY([pts])
        f = QgsFeature()
        f.setGeometry(geom)
        f.setAttributes([cname])
        
        # Lưu vào đúng layer đang chọn
        active_layer.dataProvider().addFeatures([f])
        active_layer.triggerRepaint()
        
        # Cập nhật lại danh sách class (Xóa bỏ lệnh ép nhảy combobox cũ)
        self.update_class_combos()
    def update_roi_fields(self):
        # Tab 4
        layer_id = self.cb_roi_layer.currentData()
        layer = QgsProject.instance().mapLayer(layer_id) if layer_id else None
        self.cb_roi_field.blockSignals(True); self.cb_roi_field.clear()
        
        # Tab 1
        if hasattr(self, 'cb_t1_lyr'):
            t1_lyr_id = self.cb_t1_lyr.currentData()
            t1_layer = QgsProject.instance().mapLayer(t1_lyr_id) if t1_lyr_id else None
            self.cb_t1_fld.blockSignals(True); self.cb_t1_fld.clear()
            
        if layer:
            for field in layer.fields():
                if field.type() == QVariant.String: 
                    self.cb_roi_field.addItem(field.name())
                    if hasattr(self, 'cb_t1_lyr'): self.cb_t1_fld.addItem(field.name())
            idx = self.cb_roi_field.findText("Class")
            if idx >= 0: 
                self.cb_roi_field.setCurrentIndex(idx)
                if hasattr(self, 'cb_t1_lyr'): self.cb_t1_fld.setCurrentIndex(idx)
                
        self.cb_roi_field.blockSignals(False)
        if hasattr(self, 'cb_t1_lyr'): self.cb_t1_fld.blockSignals(False)
        self.update_class_combos()

    def update_class_combos(self):
        layer_id = self.cb_roi_layer.currentData()
        field_name = self.cb_roi_field.currentText()
        layer = QgsProject.instance().mapLayer(layer_id) if layer_id else None
        
        classes = set()
        if layer and field_name:
            for f in layer.getFeatures():
                val = f.attribute(field_name)
                if val: classes.add(str(val))
                
        c_list = sorted(list(classes))
        c1, c2 = self.cb_c1.currentText(), self.cb_c2.currentText()
        self.cb_c1.clear(); self.cb_c2.clear()
        self.cb_c1.addItems(c_list)
        self.cb_c2.addItem(LANG_DICT.get(self.current_lang, LANG_DICT['VI']).get('opt_all', 'All (1 vs All)'))
        self.cb_c2.addItems(c_list)
        if c1 in c_list: self.cb_c1.setCurrentText(c1)
        if c2 in [self.cb_c2.itemText(i) for i in range(self.cb_c2.count())]: self.cb_c2.setCurrentText(c2)
        
        # Cập nhật cho Tab 1
        if hasattr(self, 'cb_t1_pos'):
            c_p, c_n = self.cb_t1_pos.currentText(), self.cb_t1_neg.currentText()
            self.cb_t1_pos.clear(); self.cb_t1_neg.clear()
            self.cb_t1_neg.addItem("[Không dùng nền]")
            self.cb_t1_pos.addItems(c_list); self.cb_t1_neg.addItems(c_list)
            if c_p in c_list: self.cb_t1_pos.setCurrentText(c_p)
            if c_n in c_list: self.cb_t1_neg.setCurrentText(c_n)

    # --- HÀM XÓA TỪNG ĐIỂM TRÊN DANH SÁCH ---
    def delete_selected_point(self):
        row = self.lst_pts.currentRow()
        if row < 0: return
        item_text = self.lst_pts.item(row).text()
        try:
            parts = item_text.split('] ')[1].split(',')
            x, y = float(parts[0].strip()), float(parts[1].strip())
        except: return

        if '[+]' in item_text:
            self.pos_points = [p for p in self.pos_points if abs(p.x()-x)>1e-4 or abs(p.y()-y)>1e-4]
        else:
            self.neg_points = [p for p in self.neg_points if abs(p.x()-x)>1e-4 or abs(p.y()-y)>1e-4]
            
        self.lst_pts.takeItem(row) # Xóa khỏi UI
        
        # Xóa và Vẽ lại điểm trên bản đồ
        self.pt_layer.dataProvider().deleteFeatures([f.id() for f in self.pt_layer.getFeatures()])
        feats = []
        for p in self.pos_points:
            f = QgsFeature(); f.setGeometry(QgsGeometry.fromPointXY(p)); f.setAttributes([1]); feats.append(f)
        for p in self.neg_points:
            f = QgsFeature(); f.setGeometry(QgsGeometry.fromPointXY(p)); f.setAttributes([0]); feats.append(f)
        if feats: self.pt_layer.dataProvider().addFeatures(feats)
        self.pt_layer.triggerRepaint()

    def run_histogram(self):
        c1, c2 = self.cb_c1.currentText(), self.cb_c2.currentText()
        if not c1: return
        is_all = ('1 vs All' in c2 or 'Tất cả' in c2 or 'Все' in c2)

        sel_bands = []
        for i in range(self.tree_hist.topLevelItemCount()):
            p = self.tree_hist.topLevelItem(i); lyr = QgsProject.instance().mapLayer(p.data(0, Qt.UserRole))
            if not lyr: continue
            for j in range(p.childCount()):
                c = p.child(j)
                if c.checkState(0) == Qt.Checked: 
                    sel_bands.append({'layer': lyr, 'b_idx': c.data(0, Qt.UserRole), 'name': f"{lyr.name()[:10]}_B{c.data(0, Qt.UserRole)}"})
        if not sel_bands: return

        layer_id = self.cb_roi_layer.currentData()
        field_name = self.cb_roi_field.currentText()
        roi_layer_active = QgsProject.instance().mapLayer(layer_id)
        if not roi_layer_active or not field_name: return

        g1 = QgsGeometry()
        for f in roi_layer_active.getFeatures():
            if str(f.attribute(field_name)) == c1: 
                g1 = g1.combine(f.geometry()) if not g1.isEmpty() else f.geometry()
        if g1.isEmpty(): return

        map_crs = self.canvas.mapSettings().destinationCrs()
        data_c1 = self.extract_pixels(g1, sel_bands, map_crs)
        c_w, c_h = self.spin_cw.value(), self.spin_ch.value()

        txt = LANG_DICT.get(self.current_lang, LANG_DICT['VI'])

        if not is_all and c2 and c2 != c1:
            g2 = QgsGeometry()
            for f in roi_layer_active.getFeatures():
                if str(f.attribute(field_name)) == c2: 
                    g2 = g2.combine(f.geometry()) if not g2.isEmpty() else f.geometry()
            data_c2 = self.extract_pixels(g2, sel_bands, map_crs)
            
            info_html = f"<div style='background:#f5f5f5; padding:5px; border:1px solid #ccc;'><b>JM Proxy Score ({c1} vs {c2}):</b><br>"
            for idx, b in enumerate(sel_bands):
                a1, a2 = np.array(data_c1[idx]), np.array(data_c2[idx])
                if len(a1)==0 or len(a2)==0: continue
                score = abs(np.mean(a1) - np.mean(a2)) / (np.std(a1) + np.std(a2) + 0.00001)
                col = "green" if score > 1.0 else ("orange" if score > 0.5 else "red")
                info_html += f"<span style='color:{col}'>- {b['name']}: {score:.3f}</span><br>"
                
                # Tự động dịch các nhãn thống kê in lên hình
                stats_info = (f"{txt['chart_jm']}: {score:.3f}\n\n"
                            f"{txt['lbl_class']} [{c1}]: {len(a1)} {txt['chart_pixels']}\n µ = {np.mean(a1):.3f} | σ = {np.std(a1):.3f}\n\n"
                            f"{txt['lbl_class']} [{c2}]: {len(a2)} {txt['chart_pixels']}\n µ = {np.mean(a2):.3f} | σ = {np.std(a2):.3f}")
                chart = HistogramChartWidget(f"Hist_{b['name']}", [
                {'name': c1, 'data': a1, 'color': Qt.blue}, 
                {'name': c2, 'data': a2, 'color': Qt.red}
                ], chart_w=c_w, chart_h=c_h, txt=txt, stats_info=stats_info)
            
                self.hl.insertWidget(0, chart)

            lbl_info = QLabel(info_html + "</div>"); self.hl.insertWidget(0, lbl_info)
            
        elif is_all:
            classes = set(str(f.attribute(field_name)) for f in roi_layer_active.getFeatures() if f.attribute(field_name) and str(f.attribute(field_name)) != c1)
            info_html = f"<div style='background:#f5f5f5; padding:5px; border:1px solid #ccc;'><b>JM Proxy Score ({c1} vs All):</b><br><table border='1' cellspacing='0' cellpadding='3'><tr><th>Target</th><th>Compare</th>"
            for b in sel_bands: info_html += f"<th>{b['name']}</th>"
            info_html += "</tr>"
            
            # Dictionary lưu điểm để tính Rank
            band_avg_scores = {b['name']: [] for b in sel_bands}
            
            for oc in classes:
                gc = QgsGeometry()
                for f in roi_layer_active.getFeatures():
                    if str(f.attribute(field_name)) == oc: 
                        gc = gc.combine(f.geometry()) if not gc.isEmpty() else f.geometry()
                data_oc = self.extract_pixels(gc, sel_bands, map_crs)
                
                info_html += f"<tr><td>{c1}</td><td>{oc}</td>"
                for idx, b in enumerate(sel_bands):
                    a1, a2 = np.array(data_c1[idx]), np.array(data_oc[idx])
                    if len(a1)==0 or len(a2)==0: score = 0
                    else: score = abs(np.mean(a1) - np.mean(a2)) / (np.std(a1) + np.std(a2) + 0.00001)
                    
                    band_avg_scores[b['name']].append(score) # Lưu điểm vào biến tạm
                    
                    col = "green" if score > 1.0 else ("orange" if score > 0.5 else "red")
                    info_html += f"<td style='color:{col}; font-weight:bold;'>{score:.2f}</td>"
                info_html += "</tr>"
                
            # XẾP HẠNG BANDS TỐT NHẤT
            ranked_bands = []
            for b_name, scores in band_avg_scores.items():
                avg_sc = sum(scores)/len(scores) if scores else 0
                ranked_bands.append((b_name, avg_sc))
            ranked_bands.sort(key=lambda x: x[1], reverse=True) # Xếp từ cao xuống thấp
            
            info_html += "</table>"

            header_rank = txt.get('chart_top_bands', 'TOP BANDS')
            info_html += f"<br><b style='color:#2196F3'>✨ {header_rank} [{c1.upper()}]:</b><br>"

            # info_html += f"<br><b style='color:#2196F3'>✨ TOP BANDS ĐỂ TÁCH BIỆT [{c1.upper()}]:</b><br>"
            for i, (b_name, sc) in enumerate(ranked_bands):
                info_html += f"<b>Top {i+1}</b>: {b_name} (Điểm TB: {sc:.3f})<br>"
                
            lbl_info = QLabel(info_html + "</div>"); self.hl.insertWidget(0, lbl_info)

    def extract_pixels(self, geom, sel_bands, map_crs):
        vsimem_path = f"/vsimem/roi_{uuid.uuid4().hex}.geojson"
        v_ds = ogr.GetDriverByName('GeoJSON').CreateDataSource(vsimem_path)
        v_lyr = v_ds.CreateLayer('roi', srs=osr.SpatialReference(map_crs.toWkt()))
        feat = ogr.Feature(v_lyr.GetLayerDefn())
        feat.SetGeometry(ogr.CreateGeometryFromWkt(geom.asWkt()))
        v_lyr.CreateFeature(feat)
        v_ds.FlushCache() 
        
        results = []
        for b in sel_bands:
            layer = b['layer']
            ds = gdal.Open(layer.source())
            if not ds: results.append([]); continue
            
            # --- FIX LỖI CỘT 0: Ép ảnh đầu ra thành Float32 để chứa được số -99999 ---
            opts = gdal.WarpOptions(
                format='MEM', 
                cutlineDSName=vsimem_path, 
                cropToCutline=True, 
                dstSRS=map_crs.toWkt(), 
                srcBands=[b['b_idx']],
                dstNodata=-99999,
                outputType=gdal.GDT_Float32 
            )
            w_ds = gdal.Warp('', ds, options=opts)
            if not w_ds: results.append([]); continue
            
            band = w_ds.GetRasterBand(1)
            w, h = w_ds.RasterXSize, w_ds.RasterYSize
            np_type = self.get_numpy_type(band.DataType)
            raw_bytes = band.ReadRaster(0, 0, w, h)
            arr = np.frombuffer(raw_bytes, dtype=np_type).reshape((h, w))
            
            # --- CHỈ XÓA NỀN -99999 VÀ NaN (Giữ lại số 0 hợp lệ của PCA) ---
            mask = (arr != -99999) & (~np.isnan(arr))
            
            results.append(arr[mask].flatten().tolist())
            w_ds = None; ds = None

        gdal.Unlink(vsimem_path)
        return results

# --- Khởi chạy ---
dock_widget = ColorSelectDock()
qgis.utils.iface.addDockWidget(Qt.RightDockWidgetArea, dock_widget)
dock_widget.show()