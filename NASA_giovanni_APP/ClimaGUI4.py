import tkinter as tk
from tkinter import messagebox, font
from PIL import Image, ImageTk
import requests
from io import BytesIO
import tkintermapview
from datetime import datetime
import pytz
from timezonefinder import TimezoneFinder
from ClimaAPP import ClimaApp

class ClimaGUI:
    """
    Clase principal para la interfaz gráfica rediseñada de la aplicación del clima.
    """

    def __init__(self, root, clima_app, main_callbacks):
        self.root = root
        self.clima_app = clima_app
        self.main_callbacks = main_callbacks
        self.tf = TimezoneFinder() # Inicializa el buscador de zonas horarias
        
        self.pinned_cities = []
        self.current_marker = None
        self.flag_images = {} # Cache para las imágenes de banderas

        self._configure_window()
        self._create_styles()
        self._create_widgets()
        self._load_pinned_cities()
        self._update_time() # Inicia el reloj

    def _configure_window(self):
        """Configura la ventana principal con el nuevo tema azul marino."""
        self.root.title("ClimaVista Pro")
        self.root.geometry("1200x750")
        self.root.configure(bg="#0042A6") # Electric Blue
        self.root.minsize(1000, 700)

    def _create_styles(self):
        """Define los estilos y fuentes para la aplicación."""
        self.default_font = font.nametofont("TkDefaultFont")
        self.default_font.configure(family="Segoe UI", size=10)
        
        # Paleta de colores
        self.COLOR_BG = "#2E96F5" #Blue Yonder
        self.COLOR_SIDEBAR = "#1e2a47"
        self.COLOR_CARD = "#1e2a47"
        self.COLOR_TEXT = "#e6f1ff"
        self.COLOR_TEXT_MUTED = "#8892b0"
        self.COLOR_ACCENT = "#64ffda" # Cyan/verde menta

        # Fuentes
        # CORRECCIÓN: Se cambió "regular" por "normal" que es un estilo válido.
        self.font_title = ("Overpass", 28, "normal")
        self.font_subtitle = ("Overpass", 12, "normal")
        self.font_temp = ("Overpass", 64, "bold")
        self.font_city = ("Overpass", 14, "normal")
        self.font_label = ("Overpass", 10, "normal")
        self.font_clock = ("Overpass", 11, "normal")

    def _get_image_from_url(self, url, size):
        """Descarga una imagen desde una URL y la convierte para Tkinter."""
        try:
            response = requests.get(url, timeout=5)
            response.raise_for_status()
            img_data = response.content
            img = Image.open(BytesIO(img_data))
            img = img.resize(size, Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        except requests.exceptions.RequestException as e:
            print(f"Error descargando imagen: {e}")
            return None

    def _create_widgets(self):
        """Crea y organiza todos los widgets en la ventana."""
        # --- Layout Principal ---
        sidebar = tk.Frame(self.root, bg=self.COLOR_SIDEBAR, width=300)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        main_content = tk.Frame(self.root, bg=self.COLOR_BG, padx=40, pady=30)
        main_content.pack(side="right", fill="both", expand=True)

        # --- Widgets de la Sidebar ---
        app_title = tk.Label(sidebar, text="ClimaVista Pro", font=("Segoe UI", 22, "bold"), bg=self.COLOR_SIDEBAR, fg=self.COLOR_ACCENT)
        app_title.pack(pady=(30, 20))
        
        search_frame = tk.Frame(sidebar, bg=self.COLOR_SIDEBAR)
        search_frame.pack(fill="x", padx=20, pady=10)
        self.search_entry = tk.Entry(search_frame, font=("Segoe UI", 11), bg="#0a192f", fg=self.COLOR_TEXT, insertbackground=self.COLOR_TEXT, relief="flat")
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 5))
        self.search_entry.bind("<Return>", self.search_city)
        
        search_button = tk.Button(search_frame, text="Buscar", command=self.search_city, bg=self.COLOR_ACCENT, fg=self.COLOR_BG, relief="flat", font=("Segoe UI", 10, "bold"))
        search_button.pack(side="right", ipady=4)
        
        # Reloj Local
        self.local_time_label = tk.Label(sidebar, text="--:--:--", font=self.font_clock, bg=self.COLOR_SIDEBAR, fg=self.COLOR_TEXT_MUTED)
        self.local_time_label.pack(pady=10)

        pinned_label = tk.Label(sidebar, text="Ciudades Ancladas", font=("Overpass", 14, "bold"), bg=self.COLOR_SIDEBAR, fg=self.COLOR_TEXT)
        pinned_label.pack(pady=(20, 10))
        
        self.pinned_frame = tk.Frame(sidebar, bg=self.COLOR_SIDEBAR)
        self.pinned_frame.pack(fill="x", padx=20)
        
        # --- Widgets del Contenido Principal ---
        self.city_label = tk.Label(main_content, text="Busca una ciudad...", font=self.font_title, bg=self.COLOR_BG, fg=self.COLOR_TEXT)
        self.city_label.pack(anchor="w")

        # --- Frame para fecha y coordenadas ---
        header_details_frame = tk.Frame(main_content, bg=self.COLOR_BG)
        header_details_frame.pack(fill="x", pady=(0, 20))

        self.date_label = tk.Label(header_details_frame, text="Elige un lugar para empezar", font=self.font_subtitle, bg=self.COLOR_BG, fg="#FFFFFF")
        self.date_label.pack(side="left")

        # CORRECCIÓN: Se añade la etiqueta que faltaba para las coordenadas.
        self.coords_label = tk.Label(header_details_frame, text="", font=self.font_subtitle, bg=self.COLOR_BG, fg="#FFFFFF")
        self.coords_label.pack(side="right")
        
        current_weather_frame = tk.Frame(main_content, bg=self.COLOR_CARD, relief="flat", borderwidth=0, highlightthickness=0)
        current_weather_frame.pack(fill="x", pady=20)
        
        self.temp_label = tk.Label(current_weather_frame, text="--°", font=self.font_temp, bg=self.COLOR_CARD, fg=self.COLOR_TEXT)
        self.temp_label.pack(side="left", padx=30, pady=20)
        
        details_frame = tk.Frame(current_weather_frame, bg=self.COLOR_CARD)
        details_frame.pack(side="left", padx=20, pady=20)
        
        self.condition_label = tk.Label(details_frame, text="Condición", font=("Segoe UI", 16), bg=self.COLOR_CARD, fg=self.COLOR_TEXT_MUTED)
        self.condition_label.pack(anchor="w")
        self.wind_label = tk.Label(details_frame, text="Viento: -- m/s", font=self.font_subtitle, bg=self.COLOR_CARD, fg=self.COLOR_TEXT)
        self.wind_label.pack(anchor="w", pady=2)
        self.precipitation_label = tk.Label(details_frame, text="Precipitación: -- mm", font=self.font_subtitle, bg=self.COLOR_CARD, fg=self.COLOR_TEXT)
        self.precipitation_label.pack(anchor="w", pady=2)

        self.reliability_label = tk.Label(details_frame, text="Fiabilidad: --", font=self.font_subtitle, bg=self.COLOR_CARD, fg=self.COLOR_TEXT)
        self.reliability_label.pack(anchor="w", pady=2)
            
        # --- MAPA INTERACTIVO ---
        self.map_widget = tkintermapview.TkinterMapView(main_content, height=250, corner_radius=10)
        self.map_widget.pack(fill="both", expand=True)
        self.map_widget.set_position(19.4326, -99.1332)
        self.map_widget.set_zoom(5)
        self.map_widget.add_right_click_menu_command(label="Clima aquí", command=self.search_on_map, pass_coords=True)

        self.reliability_label.config(text="Fiabilidad: 95% (Satélite)")

    def _update_time(self):
        """Actualiza la hora local y la hora de las ciudades ancladas cada segundo."""
        # Hora Local
        now = datetime.now()
        self.local_time_label.config(text=f"Hora Local: {now.strftime('%H:%M:%S')}")

        # Horas de ciudades ancladas
        for widget in self.pinned_frame.winfo_children():
            if hasattr(widget, "timezone"):
                try:
                    tz = pytz.timezone(widget.timezone)
                    tz_time = datetime.now(tz)
                    widget.time_label.config(text=tz_time.strftime('%H:%M:%S'))
                except pytz.UnknownTimeZoneError:
                    widget.time_label.config(text="--:--:--")
        
        self.root.after(1000, self._update_time)

    def search_on_map(self, coords):
        lat, lon = coords
        self.update_weather(lat, lon, "Ubicación del Mapa", None)

    def search_city(self, event=None):
        city_name = self.search_entry.get().strip()
        if not city_name:
            messagebox.showwarning("Búsqueda vacía", "Por favor, ingresa el nombre de una ciudad.")
            return

        lat, lon, country_code = self.main_callbacks['get_coords_and_country'](city_name)

        if lat is not None and lon is not None:
            self.update_weather(lat, lon, city_name, country_code)
        else:
            messagebox.showerror("Error", f"No se pudieron encontrar las coordenadas para '{city_name}'.")
    
    def update_weather(self, lat, lon, city_name, country_code):
        weather_data = self.clima_app.obtener_clima_actual(lat, lon)

        if "error" in weather_data:
            messagebox.showerror("Error de API", weather_data["error"])
            return
        
        self.map_widget.set_position(lat, lon)
        if self.current_marker:
            self.current_marker.delete()
        self.current_marker = self.map_widget.set_marker(lat, lon, text=city_name)

        self.city_label.config(text=city_name)
        self.coords_label.config(text=f"Lat: {lat:.4f} | Lon: {lon:.4f}")
        self.date_label.config(text=datetime.now().strftime('%A, %d de %B de %Y'))
        self.temp_label.config(text=f"{weather_data.get('temperatura', '--')}°")
        self.wind_label.config(text=f"Viento: {weather_data.get('velocidad_viento', '--')} m/s")
        self.precipitation_label.config(text=f"Precipitación: {weather_data.get('precipitacion', '--')} mm")

        # ... (código de condición del clima) ...

        # Obtener zona horaria para añadir a la ciudad anclada
        timezone_str = self.tf.timezone_at(lng=lon, lat=lat)
        self._add_to_pinned(city_name, weather_data, country_code, timezone_str)

    def _add_to_pinned(self, city_name, weather_data, country_code, timezone_str):
        # Evita duplicados
        if any(c['name'] == city_name for c in self.pinned_cities):
            return

        if len(self.pinned_cities) >= 2:
            self.pinned_cities.pop(0)

        self.pinned_cities.append({
            "name": city_name,
            "temp": weather_data.get('temperatura', '--'),
            "condition": self.condition_label.cget("text"),
            "country_code": country_code,
            "timezone": timezone_str
        })
        self._update_pinned_display()
    
    def _load_pinned_cities(self):
        # Esta función puede mejorarse para guardar y cargar las ciudades ancladas
        # entre sesiones, por ahora se deja simple.
        pass

    def _update_pinned_display(self):
        for widget in self.pinned_frame.winfo_children():
            widget.destroy()

        for city in reversed(self.pinned_cities):
            card = tk.Frame(self.pinned_frame, bg=self.COLOR_CARD)
            card.pack(fill="x", pady=5)
            card.timezone = city.get("timezone", None) # Guardar timezone en el widget

            flag_label = tk.Label(card, bg=self.COLOR_CARD)
            flag_label.pack(side="left", padx=10, pady=10)

            if city["country_code"]:
                flag_url = f"https://flagsapi.com/{city['country_code']}/shiny/64.png"
                if flag_url not in self.flag_images:
                     self.flag_images[flag_url] = self._get_image_from_url(flag_url, (40, 30))
                
                if self.flag_images[flag_url]:
                    flag_label.config(image=self.flag_images[flag_url])

            info_frame = tk.Frame(card, bg=self.COLOR_CARD)
            info_frame.pack(side="left", fill="x", expand=True)

            tk.Label(info_frame, text=city['name'], font=self.font_city, bg=self.COLOR_CARD, fg=self.COLOR_TEXT).pack(anchor="w")
            
            time_label = tk.Label(info_frame, text="--:--:--", font=self.font_clock, bg=self.COLOR_CARD, fg=self.COLOR_TEXT_MUTED)
            time_label.pack(anchor="w")
            card.time_label = time_label # Referencia para actualizar el reloj


