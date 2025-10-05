import tkinter as tk
from tkinter import messagebox, scrolledtext
from ClimaAPP import ClimaApp
from geopy.geocoders import Nominatim
import os

class ClimaGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("🌤️ App del Clima")
        self.master.geometry("500x600")

        # Configuración
        self.API_KEY = "XPVM7eAngkPMbfWSvsmegkH5ZPZ4KjbSt2fvoPeD"
        self.HISTORIAL_FILE = "historial_clima.json"

        self.app = ClimaApp(self.API_KEY)
        self.app.cargar_historial(self.HISTORIAL_FILE)

        # Widgets
        tk.Label(master, text="Ingrese ciudad:").pack(pady=5)
        self.ciudad_entry = tk.Entry(master, width=40)
        self.ciudad_entry.pack()

        tk.Button(master, text="Consultar Clima", command=self.consultar_clima).pack(pady=10)

        tk.Button(master, text="Ver Historial", command=self.ver_historial).pack(pady=5)
        tk.Button(master, text="Guardar Historial", command=self.guardar_historial).pack(pady=5)

        self.resultado = scrolledtext.ScrolledText(master, width=60, height=20)
        self.resultado.pack(pady=10)

    def obtener_coordenadas(self, ciudad):
        geolocator = Nominatim(user_agent="clima_app")
        try:
            location = geolocator.geocode(ciudad, timeout=10)
            if location:
                return location.latitude, location.longitude
            else:
                messagebox.showerror("Error", f"No se encontró la ciudad '{ciudad}'")
                return None, None
        except Exception as e:
            messagebox.showerror("Error", f"Error obteniendo coordenadas: {e}")
            return None, None

    def consultar_clima(self):
        ciudad = self.ciudad_entry.get().strip()
        if not ciudad:
            messagebox.showwarning("Advertencia", "Debes ingresar el nombre de una ciudad")
            return

        lat, lon = self.obtener_coordenadas(ciudad)
        if lat is not None and lon is not None:
            self.resultado.delete(1.0, tk.END)
            self.resultado.insert(tk.END, f"🔍 Buscando clima para {ciudad}...\n")
            datos_clima = self.app.obtener_clima_actual(lat, lon)
            if "error" in datos_clima:
                self.resultado.insert(tk.END, f"❌ {datos_clima['error']}\n")
            else:
                texto = (
                    f"📍 Latitud: {datos_clima['latitud']}\n"
                    f"📍 Longitud: {datos_clima['longitud']}\n"
                    f"🌡️ Temperatura: {datos_clima['temperatura']} °C\n"
                    f"💨 Velocidad del viento: {datos_clima['velocidad_viento']} m/s\n"
                    f"☔ Precipitación: {datos_clima['precipitacion']} mm/día\n"
                    f"🕐 Consulta: {datos_clima['fecha_consulta']}\n"
                )
                self.resultado.insert(tk.END, texto)

    def ver_historial(self):
        self.resultado.delete(1.0, tk.END)
        historial = self.app.historial[-5:]
        if not historial:
            self.resultado.insert(tk.END, "📝 No hay consultas en el historial\n")
        else:
            self.resultado.insert(tk.END, "📋 Historial de consultas:\n")
            for i, consulta in enumerate(historial, 1):
                self.resultado.insert(tk.END, f"{i}. Lat: {consulta['latitud']}, Lon: {consulta['longitud']} - {consulta['temperatura']}°C - {consulta['fecha_consulta']}\n")

    def guardar_historial(self):
        self.app.guardar_historial(self.HISTORIAL_FILE)
        messagebox.showinfo("Información", "Historial guardado correctamente")