import sys
import threading
import pyqtgraph as pg
from datetime import datetime
from PyQt6 import QtWidgets, QtCore, QtGui
from client import TVACClient
from monitor import MonitorModule

class TVACDashboard(QtWidgets.QMainWindow):
    def __init__(self):
        super().__init__()
        
        # --- Módulos de Backend ---
        self.cliente = TVACClient()
        self.monitor = MonitorModule(self.cliente)
        
        # --- Variables de Control de Gráficas ---
        self.ultimo_x = 0
        self.tiempo_x = []
        self.datos_presion = []
        self.datos_temp = [[] for _ in range(8)] 

        self._configurar_ventana()
        self._crear_widgets()
        
        
        self.timer = QtCore.QTimer()
        self.timer.timeout.connect(self.actualizar_todo)
        
        QtCore.QTimer.singleShot(1000, self.timer.start)

        # CMD 
        threading.Thread(target=self.escuchar_cmd, daemon=True).start()

    def _configurar_ventana(self):
        self.setWindowTitle("Control Remoto UNSAM TVAC - UI & Terminal")
        self.setMinimumSize(1000, 750)
        self.setStyleSheet("background-color: #0b0b0b; color: #FFFFFF;")
        self.central_widget = QtWidgets.QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout_principal = QtWidgets.QVBoxLayout(self.central_widget)

    def _crear_widgets(self):
        # 1. ENCABEZADO
        header = QtWidgets.QHBoxLayout()
        self.lbl_receta = QtWidgets.QLabel("RECIPE: --")
        self.lbl_receta.setStyleSheet("font-size: 20px; font-weight: bold; color: #D4E157;")
        self.lbl_paso = QtWidgets.QLabel("STEP: --")
        self.lbl_paso.setStyleSheet("font-size: 20px; color: #00FFFF;")
        header.addWidget(self.lbl_receta)
        header.addStretch()
        header.addWidget(self.lbl_paso)
        self.layout_principal.addLayout(header)

        # 2. GRÁFICOS
        # Presión 
        self.plt_presion = pg.PlotWidget(title="Chamber Pressure (Torr)")
        self.plt_presion.setLogMode(False, True) 
        self.plt_presion.showGrid(x=True, y=True)
        self.curva_p = self.plt_presion.plot(pen=pg.mkPen('r', width=2))
        
        # Temperaturas
        self.plt_temp = pg.PlotWidget(title="Temperatures (°C)")
        self.plt_temp.showGrid(x=True, y=True)
        self.plt_temp.addLegend()
        self.curvas_t = []
        colores = ['#FF5252', '#FF4081', '#E040FB', '#7C4DFF', '#536DFE', '#448AFF', '#40C4FF', '#18FFFF']
        for i in range(8):
            c = self.plt_temp.plot(pen=pg.mkPen(colores[i], width=1.5), name=f"TC{i+1}")
            self.curvas_t.append(c)

        self.layout_principal.addWidget(self.plt_presion)
        self.layout_principal.addWidget(self.plt_temp)

        
        botones = QtWidgets.QHBoxLayout()
        btn_start = QtWidgets.QPushButton("START / MONITOR")
        btn_start.setStyleSheet("background-color: #1B5E20; height: 50px; font-weight: bold;")
        btn_start.clicked.connect(self.iniciar_proceso_completo)

        btn_stop = QtWidgets.QPushButton("STOP ALL")
        btn_stop.setStyleSheet("background-color: #B71C1C; height: 50px; font-weight: bold;")
        btn_stop.clicked.connect(lambda: self.parada_emergencia("Manual Stop"))

        botones.addWidget(btn_start)
        botones.addWidget(btn_stop)
        self.layout_principal.addLayout(botones)

    def actualizar_todo(self):
        res = self.cliente.enviar_raw("DATA")
        if res and ";" in res:
            try:
                partes = res.split(";")
                
                self.lbl_receta.setText(f"RECIPE: {partes[0].strip()}")
                self.lbl_paso.setText(f"STEP: {partes[1].strip()}")

                
                self.ultimo_x += 1
                self.tiempo_x.append(self.ultimo_x)
                
                # Presión (Índice 10)
                val_p = float(partes[10])
                self.datos_presion.append(val_p)
                self.curva_p.setData(self.tiempo_x, self.datos_presion)

                # Temperaturas (Índices 28 a 35)
                for i in range(8):
                    val_t = float(partes[28 + i])
                    self.datos_temp[i].append(val_t)
                    self.curvas_t[i].setData(self.tiempo_x, self.datos_temp[i])

                # Recorte de memoria 
                if len(self.tiempo_x) > 3600:
                    self.tiempo_x.pop(0)
                    self.datos_presion.pop(0)
                    for i in range(8): self.datos_temp[i].pop(0)

            except (ValueError, IndexError):
                pass 

    def escuchar_cmd(self):
        """Consola CMD activa en paralelo a la UI"""
        print("\n" + "="*40)
        print("SISTEMA TVAC: CONSOLA DE COMANDOS ACTIVA")
        print("Comandos locales: MONITOR, STOP_MONITOR, EXIT")
        print("Otros: START, STOP, DATA, VENT, SVER, etc.")
        print("="*40)
        
        while True:
            
            cmd = input("TVAC> ").strip().upper()
            if not cmd: continue
            
            if cmd == "EXIT":
                QtWidgets.QApplication.quit()
                break
                
            elif cmd == "MONITOR":
                self.monitor.iniciar_monitoreo()
                print("[SISTEMA] Grabado de .csv iniciado.")
                
            elif cmd == "STOP_MONITOR":
                
                resultado = self.monitor.detener_monitoreo()
                print(f"[SISTEMA] {resultado}")
                
            else:
                
                resp = self.cliente.enviar_raw(cmd)
                print(f"RESPUESTA EQUIPO: {resp}")

    def iniciar_proceso_completo(self):
        # Primero grabamos, luego damos la orden al equipo
        self.monitor.iniciar_monitoreo()
        self.cliente.enviar_raw("START")
        print("[SISTEMA] Monitoreo y Proceso Iniciados.")

    def parada_emergencia(self, motivo):
        self.cliente.enviar_raw("STOP")
        self.monitor.detener_monitoreo()
        QtWidgets.QMessageBox.critical(self, "ALERTA", f"Sistema Detenido: {motivo}")