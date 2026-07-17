"""Lógica central del backup: comprimir una carpeta en un .zip con fecha/hora
y opcionalmente limpiar backups antiguos. Sin dependencias externas.

Separado de back_up.py (CLI) y gui.py (interfaz gráfica) para que ambos
reutilicen exactamente el mismo código en vez de duplicar la lógica.
"""
import datetime
import logging
import os
import zipfile

logger = logging.getLogger("backup_core")


def crear_nombre_backup():
    fecha_hora = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    return f"backup_{fecha_hora}.zip"


def _es_subcarpeta(posible_hija, posible_padre):
    padre = os.path.abspath(posible_padre)
    hija = os.path.abspath(posible_hija)
    return os.path.commonpath([padre, hija]) == padre


def crear_backup(carpeta_origen, carpeta_destino, on_progress=None):
    """Comprime carpeta_origen en un .zip dentro de carpeta_destino.

    on_progress(mensaje) se llama por cada evento relevante (archivo agregado,
    errores, resumen final) — permite que una GUI muestre progreso sin
    acoplarse a print(). Devuelve la ruta del backup creado, o None si falló.
    """

    def informar(msg):
        logger.info(msg)
        if on_progress:
            on_progress(msg)

    if not os.path.isdir(carpeta_origen):
        informar(f"Error: la carpeta de origen '{carpeta_origen}' no existe o no es una carpeta")
        return None

    os.makedirs(carpeta_destino, exist_ok=True)

    nombre_backup = crear_nombre_backup()
    ruta_backup = os.path.join(carpeta_destino, nombre_backup)
    ruta_backup_abs = os.path.abspath(ruta_backup)

    informar(f"Creando backup en '{ruta_backup}'...")

    # Si el destino vive dentro del origen (ej. "./backups" dentro de la
    # carpeta que se respalda), sin esto cada corrida empaquetaría también
    # los .zip de corridas anteriores, creciendo sin control.
    destino_dentro_de_origen = _es_subcarpeta(carpeta_destino, carpeta_origen)
    base_dir = os.path.dirname(os.path.abspath(carpeta_origen)) or carpeta_origen

    archivos_agregados = 0
    try:
        with zipfile.ZipFile(ruta_backup, "w", zipfile.ZIP_DEFLATED) as zip_file:
            for carpeta_actual, subcarpetas, archivos in os.walk(carpeta_origen):
                if destino_dentro_de_origen and _es_subcarpeta(carpeta_actual, carpeta_destino):
                    subcarpetas[:] = []  # no bajar a la carpeta de backups
                    continue
                for archivo in archivos:
                    ruta_archivo = os.path.join(carpeta_actual, archivo)
                    if os.path.abspath(ruta_archivo) == ruta_backup_abs:
                        continue
                    try:
                        ruta_relativa = os.path.relpath(ruta_archivo, base_dir)
                        zip_file.write(ruta_archivo, ruta_relativa)
                        archivos_agregados += 1
                        informar(f"Añadido: {ruta_relativa}")
                    except (PermissionError, OSError) as e:
                        informar(f"Aviso: no se pudo leer '{ruta_archivo}' ({e}), se omite")
    except OSError as e:
        informar(f"Error creando el backup: {e}")
        if os.path.exists(ruta_backup):
            os.remove(ruta_backup)
        return None

    if archivos_agregados == 0:
        informar("Aviso: no se agregó ningún archivo (carpeta vacía o todos ilegibles)")

    tam_mb = os.path.getsize(ruta_backup) / (1024 * 1024)
    informar(f"Backup completado: {ruta_backup} ({tam_mb:.2f} MB, {archivos_agregados} archivos)")
    return ruta_backup


def limpiar_backups_antiguos(carpeta_destino, mantener=5, on_progress=None):
    """Conserva solo los `mantener` backups más recientes en carpeta_destino
    y borra el resto. El nombre "backup_YYYY-MM-DD_HH-MM-SS.zip" ya ordena
    cronológicamente como texto, así que no hace falta leer metadatos."""

    def informar(msg):
        logger.info(msg)
        if on_progress:
            on_progress(msg)

    if mantener < 1 or not os.path.isdir(carpeta_destino):
        return []

    backups = sorted(
        f for f in os.listdir(carpeta_destino)
        if f.startswith("backup_") and f.endswith(".zip")
    )
    sobrantes = backups[:-mantener] if len(backups) > mantener else []

    eliminados = []
    for nombre in sobrantes:
        ruta = os.path.join(carpeta_destino, nombre)
        try:
            os.remove(ruta)
            eliminados.append(ruta)
            informar(f"Eliminado backup antiguo: {nombre}")
        except OSError as e:
            informar(f"Aviso: no se pudo eliminar '{nombre}' ({e})")

    return eliminados
