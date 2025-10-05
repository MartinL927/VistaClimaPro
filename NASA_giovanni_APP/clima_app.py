import requests

API_Key="XPVM7eAngkPMbfWSvsmegkH5ZPZ4KjbSt2fvoPeD"

# def obtener_datos_nasa():
#     url = f"https://api.nasa.gov/insight_weather/?api_key={API_Key}&feedtype=json&ver=1.0"
    
#     try:
#         respuesta = requests.get(url)
#         datos = respuesta.json()

#         # Manejo de error OVER_RATE_LIMIT
#         if "error" in datos and datos["error"].get("code") == "OVER_RATE_LIMIT":
#             print("⚠ Límite de peticiones excedido. Espera antes de volver a intentar...")
#             return None

#         print("Datos de la NASA obtenidos exitosamente!")
#         return datos

#     except Exception as e:
#         print(f"Error al obtener datos: {e}")
#         return None

def obtener_clima():
    url = f"https://api.nasa.gov/insight_weather/?api_key={API_Key}&feedtype=json&ver=1.0"
    
    try:
        respuesta = requests.get(url)
        datos = respuesta.json()

        # Manejo de error OVER_RATE_LIMIT
        if "error" in datos and datos["error"].get("code") == "OVER_RATE_LIMIT":
            print("⚠ Límite de peticiones excedido. Espera antes de volver a intentar...")
            return None

        print("Datos de la NASA obtenidos exitosamente!")
        return datos

    except Exception as e:
        print(f"Error al obtener datos: {e}")
        return None

def mostrar_menu():
    print("\n=== APP DEL CLIMA NASA ===")
    print("1. Obtener datos climáticos")
    print("2. Información del proyecto")
    print("3. Salir")

def main():
    while True:
        mostrar_menu()
        opcion = input("\nSelecciona una opción (1-3): ")
        
        if opcion == "1":
            obtener_clima()
        elif opcion == "2":
            print("\nEsta app usa datos de la NASA para mostrar información climática")
        elif opcion == "3":
            print("¡Gracias por usar nuestra app!")
            break
        else:
            print("Opción no válida")

# if __name__ == "__main__":
#     datos_nasa = obtener_datos_nasa()
#     if datos_nasa:
#         print(datos_nasa)
#     else:
#         print("No se pudieron obtener datos de la NASA.")

if __name__ == "__main__":
    main()