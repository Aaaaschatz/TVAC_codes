class TerminalModule:
    def __init__(self, cliente, mod_monitor):
        self.cliente = cliente
        self.monitor = mod_monitor

    def ejecutar_interfaz(self):
        print("--- Terminal de Control TVAC (Modo Libre) ---")
        print("Comandos: 'monitor', 'stop_monitor', 'salir' o cualquier comando del manual.")

        while True:
            user_input = input("\nTVAC > ").strip()

            if user_input.lower() == 'salir':
                self.monitor.detener_monitoreo()
                break
            elif user_input.lower() == 'monitor':
                self.monitor.iniciar_monitoreo()
            elif user_input.lower() == 'stop_monitor':
                print(self.monitor.detener_monitoreo())
            else:
                
                
                resultado = self.cliente.enviar_raw(user_input)
                print(f"Respuesta del Sistema: {resultado}")