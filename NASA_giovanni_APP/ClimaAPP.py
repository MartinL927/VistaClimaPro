import requests
import json
from datetime import datetime, timedelta
import os

# La fecha se calcula una sola vez al iniciar el script
ayer = (datetime.now() - timedelta(days=3)).strftime("%Y%m%d")

class ClimaApp:
    """Clase para obtener, procesar y mostrar información del clima usando la NASA POWER API."""
    BASE_URL = "https://power.larc.nasa.gov/api/temporal/daily/point"

    def __init__(self, api_key=None, guardar_historial=True):
        self.api_key = api_key if api_key else "DEMO_KEY"
        self.historial = []
        self.guardar_historial_auto = guardar_historial

    def obtener_clima_actual(self, latitud, longitud):
        """Obtiene el clima actual de una ubicación dada por latitud y longitud."""
        params = {
            "start": ayer,
            "end": ayer,
            "latitude": round(latitud, 2),
            "longitude": round(longitud, 2),
            # El parámetro correcto es PRECTOT, no PRECTOTCORR
            "parameters": "T2M,WS10M,PRECTOT",
            "community": "RE",
            "format": "JSON",
        }
        if self.api_key:
            params["apikey"] = self.api_key
        try:
            respuesta = requests.get(self.BASE_URL, params=params, timeout=10)
            if respuesta.status_code == 200:
                datos = respuesta.json()
                return self._procesar_datos_clima(datos, latitud, longitud)
            else:
                return {"error": f"Error {respuesta.status_code}: {respuesta.reason}"}
        except requests.exceptions.Timeout:
            return {"error": "Tiempo de conexión agotado"}
        except requests.exceptions.RequestException as e:
            return {"error": f"Error de conexión: {str(e)}"}

    def _procesar_datos_clima(self, datos, latitud, longitud):
        """Procesa los datos obtenidos desde NASA POWER."""
        try:
            # Asegurarse de que hay datos antes de procesar
            if "T2M" not in datos.get("properties", {}).get("parameter", {}):
                 return {"error": "La respuesta de la API no contiene datos de temperatura."}

            dia = list(datos["properties"]["parameter"]["T2M"].keys())[0]

            info_clima = {
                "latitud": round(latitud, 2),
                "longitud": round(longitud, 2),
                "temperatura": datos["properties"]["parameter"]["T2M"][dia],
                "velocidad_viento": datos["properties"]["parameter"]["WS10M"][dia],
                # --- CORRECCIÓN CLAVE AQUÍ ---
                # La API devuelve 'PRECTOT', no 'PRECTOTCORR' con los parámetros que pedimos.
                "precipitacion": datos["properties"]["parameter"]["PRECTOTCORR"][dia],
                "fecha_consulta": ayer,
            }

            self.historial.append(info_clima.copy())

            if self.guardar_historial_auto:
                self.guardar_historial()

            return info_clima

        except (KeyError, IndexError) as e:
             # Este error es más específico y ayuda a depurar si la API cambia
            return {"error": f"Error procesando datos: La estructura de la respuesta de la API no es la esperada. Falta la clave: {e}"}
        except Exception as e:
            return {"error": f"Error inesperado procesando datos: {str(e)}"}

    def mostrar_clima(self, datos_clima):
        """Muestra los datos del clima de forma bonita en la consola."""
        if "error" in datos_clima:
            print(f"\n❌ Error: {datos_clima['error']}")
            return

        print("\n" + "="*50)
        print("🌤️  INFORMACIÓN DEL CLIMA (NASA POWER API)")
        print("="*50)
        print(f"📍 Latitud: {datos_clima['latitud']}")
        print(f"📍 Longitud: {datos_clima['longitud']}")
        print(f"🌡️ Temperatura: {datos_clima['temperatura']} °C")
        print(f"💨 Velocidad del viento: {datos_clima['velocidad_viento']} m/s")
        print(f"☔ Precipitación: {datos_clima['precipitacion']} mm/día")
        print(f"🕐 Consulta: {datos_clima['fecha_consulta']}")
        print("="*50)

    def guardar_historial(self, archivo="historial_clima.json"):
        """Guarda el historial en un archivo JSON."""
        try:
            with open(archivo, "w", encoding="utf-8") as f:
                json.dump(self.historial, f, ensure_ascii=False, indent=2)
            # No imprimimos en la GUI para no llenar la consola
            # print(f"\n💾 Historial guardado en {archivo}")
        except Exception as e:
            print(f"❌ Error al guardar historial: {e}")

    def cargar_historial(self, archivo="historial_clima.json"):
        """Carga el historial desde un archivo JSON."""
        try:
            if os.path.exists(archivo):
                with open(archivo, "r", encoding="utf-8") as f:
                    self.historial = json.load(f)
                # print(f"\n📂 Historial cargado desde {archivo}")
        except Exception as e:
            print(f"❌ Error al cargar historial: {e}")
