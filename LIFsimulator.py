import sys
import numpy as np
import pyqtgraph as pg
from PyQt5.QtWidgets import (QApplication, QMainWindow, QVBoxLayout, 
                             QWidget, QSlider, QLabel, QHBoxLayout)
from PyQt5.QtCore import Qt, QTimer


V_REST = -70.0      
V_TH = -55.0        
V_RESET = -75.0     
V_SPIKE = 40.0      
R_M = 10.0          
TAU = 10.0          
T_REF = 2.0         
DT = 0.5            

class LIFSimulator(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Leaky Integrate-and-Fire: LIF")
        self.resize(900, 600)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        pg.setConfigOptions(antialias=True) 
        self.graph_widget = pg.PlotWidget()
        self.graph_widget.setBackground('#1e1e1e') 
        self.graph_widget.setTitle("Membrane Voltage Oscilloscope", color="w", size="14pt")
        self.graph_widget.setLabel('left', 'Voltage (mV)', color='white', size='12pt')
        self.graph_widget.setLabel('bottom', 'Time (ms)', color='white', size='12pt')
        self.graph_widget.setYRange(-85, 50)
        self.graph_widget.showGrid(x=True, y=True, alpha=0.3)
        layout.addWidget(self.graph_widget)

        self.voltage_curve = self.graph_widget.plot(pen=pg.mkPen('#00a8ff', width=2))
        
        thresh_line = pg.InfiniteLine(angle=0, movable=False, pen=pg.mkPen('r', width=2, style=Qt.DashLine))
        thresh_line.setPos(V_TH)
        self.graph_widget.addItem(thresh_line)

        rest_line = pg.InfiniteLine(angle=0, movable=False, pen=pg.mkPen('g', width=2, style=Qt.DotLine))
        rest_line.setPos(V_REST)
        self.graph_widget.addItem(rest_line)

        slider_layout = QHBoxLayout()
        
        self.slider_label = QLabel("Injected Current (nA): 0.50")
        self.slider_label.setStyleSheet("font-size: 14px; font-weight: bold; color: white;")
        self.slider_label.setFixedWidth(200)
        
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setMinimum(0)
        self.slider.setMaximum(300) 
        self.slider.setValue(50)    
        self.slider.setTickPosition(QSlider.TicksBelow)
        self.slider.setTickInterval(50)
        self.slider.valueChanged.connect(self.update_slider_label)

        slider_layout.addWidget(self.slider_label)
        slider_layout.addWidget(self.slider)
        
        slider_container = QWidget()
        slider_container.setLayout(slider_layout)
        slider_container.setStyleSheet("background-color: #2d2d2d; padding: 10px; border-radius: 5px;")
        layout.addWidget(slider_container)

        self.window_size = 100.0
        self.num_points = int(self.window_size / DT)
        self.t_data = np.linspace(-self.window_size, 0, self.num_points)
        self.v_data = np.full(self.num_points, V_REST)
        
        self.v_current = V_REST
        self.t_ref_remaining = 0.0

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_simulation)
        self.timer.start(10) 

    def update_slider_label(self, value):
        current = value / 100.0
        self.slider_label.setText(f"Injected Current (nA): {current:.2f}")

    def update_simulation(self):
        I_inj = self.slider.value() / 100.0
        v_plot = self.v_current

        if self.t_ref_remaining > 0:
            self.v_current = V_RESET
            self.t_ref_remaining -= DT
            v_plot = self.v_current
        else:
            dv = (-(self.v_current - V_REST) + R_M * I_inj) * (DT / TAU)
            self.v_current += dv
            
            if self.v_current >= V_TH:
                v_plot = V_SPIKE
                self.v_current = V_RESET
                self.t_ref_remaining = T_REF

        self.v_data = np.roll(self.v_data, -1)
        self.v_data[-1] = v_plot
        
        self.voltage_curve.setData(self.t_data, self.v_data)


if __name__ == '__main__':
    app = QApplication(sys.argv)
    
    app.setStyle("Fusion")
    
    main_window = LIFSimulator()
    main_window.show()
    sys.exit(app.exec_())
