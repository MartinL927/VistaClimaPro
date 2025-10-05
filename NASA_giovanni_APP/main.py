import tkinter as tk
# Asegúrate de que tu archivo de GUI se llame 'ClimaGUI_llamativa.py'
# o cambia el nombre en la siguiente línea para que coincida.
from ClimaGUI4 import ClimaGUI 
from ClimaAPP import ClimaApp
from geopy.geocoders import Nominatim

def obtener_coordenadas_y_pais(ciudad):
    """
    Convierte el nombre de una ciudad a coordenadas (lat, lon) y CÓDIGO DE PAÍS.
    Esta función es esencial para que la nueva GUI pueda mostrar las banderas.
    """
    geolocator = Nominatim(user_agent="clima_app_gui_final")
    try:
        # Usar language='en' para obtener un 'country_code' consistente
        location = geolocator.geocode(ciudad, language='en', timeout=10)
        if location:
            # La info de la dirección está en el atributo 'raw'
            address = location.raw.get('address', {})
            country_code = address.get('country_code', '').upper()
            return location.latitude, location.longitude, country_code
        else:
            print(f"❌ No se encontró la ciudad '{ciudad}'.")
            return None, None, None
    except Exception as e:
        print(f"❌ Error obteniendo coordenadas: {e}")
        return None, None, None

def main():
    """
    Función principal que configura e inicia la aplicación.
    """
    # --- CONFIGURACIÓN ---
    API_KEY = "XPVM7eAngkPMbfWSvsmegkH5ZPZ4KjbSt2fvoPeD" # Tu API Key
    HISTORIAL_FILE = "historial_clima.json"

    # --- INICIALIZAR LÓGICA DE LA APP ---
    app_logic = ClimaApp(API_KEY, guardar_historial=True)
    app_logic.cargar_historial(HISTORIAL_FILE)
    
    # --- INICIALIZAR GUI ---
    root = tk.Tk()
    
    # Pasamos la función correcta a la GUI para que pueda obtener el código del país.
    main_callbacks = {
        'get_coords_and_country': obtener_coordenadas_y_pais
    }
    
    gui = ClimaGUI(root, app_logic, main_callbacks)
    
    # --- MANEJO DEL CIERRE DE VENTANA ---
    def on_closing():
        """Guarda el historial antes de cerrar."""
        app_logic.guardar_historial(HISTORIAL_FILE)
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # --- EJECUTAR LA APLICACIÓN ---
    root.mainloop()

if __name__ == "__main__":
    main()