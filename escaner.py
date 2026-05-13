import cv2
from pyzbar import pyzbar
import mysql.connector

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'A7Padilla52',
    'database': 'simtam_db'
}

def conectar():
    return mysql.connector.connect(**DB_CONFIG)

def buscar_por_codigo(codigo):
    conn = conectar()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT 'servicio' AS tipo, nombre_servicio AS nombre, "
        "precio FROM servicio WHERE codigo_qr = %s", (codigo,)
    )
    resultado = cursor.fetchone()

    if not resultado:
        cursor.execute(
            "SELECT 'refaccion' AS tipo, nombre, "
            "precio_unitario AS precio FROM refaccion "
            "WHERE codigo_barras = %s", (codigo,)
        )
        resultado = cursor.fetchone()

    cursor.close()
    conn.close()
    return resultado

def iniciar_escaner(ip_webcam_url):
    print(f"Conectando a {ip_webcam_url}...")
    cap = cv2.VideoCapture(ip_webcam_url)

    if not cap.isOpened():
        print("No se pudo conectar al celular. Verifica la IP.")
        return

    print("Escáner activo. Apunta al código QR o de barras. Presiona Q para salir.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error al leer el video.")
            break

        codigos = pyzbar.decode(frame)
        for codigo in codigos:
            dato = codigo.data.decode('utf-8')
            print(f"\nCódigo detectado: {dato}")
            resultado = buscar_por_codigo(dato)
            if resultado:
                print(f" Encontrado: {resultado['tipo'].upper()}")
                print(f"   Nombre: {resultado['nombre']}")
                print(f"   Precio: ${resultado['precio']:.2f}")
            else:
                print(f" Código '{dato}' no encontrado en la base de datos.")

        cv2.imshow('SIMTAM — Escaner IoT (Q para salir)', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    IP = "http://10.33.24.115:8080/video"
    iniciar_escaner(IP)