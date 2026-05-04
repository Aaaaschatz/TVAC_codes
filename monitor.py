import threading
import csv
import time
from datetime import datetime

class MonitorModule:
    def __init__(self, cliente):
        self.cliente = cliente
        self.streaming_activo = False
        self.archivo_actual = ""

    def iniciar_monitoreo(self, intervalo=2):
        if self.streaming_activo:
            print("[SISTEMA] El monitoreo ya está activo.")
            return
        
        # Genera archivo basado en fecha y hora
        timestamp_archivo = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.archivo_actual = f"datos_tvac_{timestamp_archivo}.csv"
        
        try:
            with open(self.archivo_actual, mode='w', newline='') as f:
                escritor = csv.writer(f)
                # Cabecera profesional
                escritor.writerow(["Timestamp", "Receta", "Paso", "Estado", "P_Chamber", "T_Platen"])
            print(f"[SISTEMA] Archivo creado: {self.archivo_actual}")
        except Exception as e:
            print(f"[ERROR] No se pudo crear el archivo: {e}")
            return

        
        self.cliente.enviar_raw(f"STREAM={intervalo}")
        self.streaming_activo = True
        
        
        threading.Thread(target=self._hilo_lectura_manual, daemon=True).start()
        print(f"[SISTEMA] Grabando datos en tiempo real...")

    def _hilo_lectura_manual(self):
        """Bucle de lectura que mapea los índices específicos del comando DATA."""
        while self.streaming_activo:
            try:
                linea = self.cliente.enviar_raw("DATA")
                if linea and ";" in linea:
                    
                    partes = linea.split(";")
                    
                    # MAPEADO DE ÍNDICES SEGÚN MANUAL:
                    # 0: Receta, 1: Paso, 2: Estado, 10: Presión Cámara, 28: Temp Fluido
                    try:
                        receta    = partes[0].strip()
                        paso      = partes[1].strip()
                        estado    = partes[2].strip()
                        p_chamber = partes[10].strip()
                        t_platen  = partes[28].strip()
                    except IndexError:
                        
                        receta = paso = estado = p_chamber = t_platen = "---"

                    ts = datetime.now().strftime("%H:%M:%S")
                    
                    
                    with open(self.archivo_actual, mode='a', newline='') as f:
                        csv.writer(f).writerow([ts, receta, paso, estado, p_chamber, t_platen])
            except Exception as e:
                
                pass
            
            time.sleep(2)

    def detener_monitoreo(self):
        """Detiene el registro, avisa al usuario y limpia la conexión."""
        print(f"\n[SISTEMA] Finalizando grabación de datos...")
        self.streaming_activo = False 
        
        
        time.sleep(1.5) 
        
        
        try:
            self.cliente.enviar_raw("UNSTREAM")
        except:
            pass

        print(f"----------------------------------------------------")
        print(f"[SISTEMA] REGISTRO FINALIZADO")
        print(f"[SISTEMA] Archivo guardado y cerrado: {self.archivo_actual}")
        print(f"----------------------------------------------------")
        return "Proceso de monitoreo detenido."