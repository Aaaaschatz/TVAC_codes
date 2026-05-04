import socket
import threading 

class TVACClient:
    def __init__(self, ip="192.168.127.112", port=8153):
        self.address = (ip, port)
        self.timeout = 20
    
        self.socket_lock = threading.Lock() 

    def enviar_raw(self, comando_texto):
        """Maneja la conexión física y el protocolo con seguridad de hilos."""
        
        
        with self.socket_lock:
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                    s.settimeout(self.timeout)
                    s.connect(self.address)
                    mensaje = (comando_texto + "\r\n").encode('utf-8')
                    s.sendall(mensaje)
                    respuesta_binaria = s.recv(8192)
                    respuesta = respuesta_binaria.decode('utf-8').strip()
                    
                    if ";" in respuesta:
                        return respuesta.split(";", 1)[1].strip()
                    return respuesta
            except Exception as e:
                return f"ERROR DE CONEXIÓN: {e}"