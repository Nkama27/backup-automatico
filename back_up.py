"""CLI del backup automático.

Uso interactivo (sin argumentos, igual que antes):
    python back_up.py

Uso no interactivo, para Task Scheduler / cron:
    python back_up.py --origen "C:\\ruta\\a\\respaldar" --destino "D:\\backups" --mantener 5
"""
import argparse
import logging
import os
import sys

from backup_core import crear_backup, limpiar_backups_antiguos


def configurar_logging(carpeta_destino):
    os.makedirs(carpeta_destino, exist_ok=True)
    log_path = os.path.join(carpeta_destino, "backup.log")
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
        handlers=[
            logging.FileHandler(log_path, encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def parse_args():
    parser = argparse.ArgumentParser(
        description="Comprime una carpeta en un .zip con fecha y hora, con retención automática."
    )
    parser.add_argument("--origen", help="Carpeta a respaldar")
    parser.add_argument("--destino", help="Carpeta donde guardar el backup (default: ./backups)")
    parser.add_argument(
        "--mantener",
        type=int,
        default=5,
        help="Cuántos backups recientes conservar (default: 5, usa 0 para no borrar ninguno)",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    carpeta_origen = args.origen or input("Ingrese la ruta de la carpeta a respaldar: ").strip()

    carpeta_destino = args.destino
    if carpeta_destino is None:
        carpeta_destino = input(
            "Ingrese la ruta donde se va a guardar el backup (deja en blanco para usar './backups'): "
        ).strip()
    if not carpeta_destino:
        carpeta_destino = "./backups"

    configurar_logging(carpeta_destino)
    logging.info("BACKUP AUTOMÁTICO — origen=%s destino=%s", carpeta_origen, carpeta_destino)

    ruta_backup = crear_backup(carpeta_origen, carpeta_destino)

    if not ruta_backup:
        print("\nEl backup no se pudo completar. Revisa backup.log para más detalle.")
        sys.exit(1)

    if args.mantener > 0:
        limpiar_backups_antiguos(carpeta_destino, mantener=args.mantener)

    print("\n¡Backup completado exitosamente!")


if __name__ == "__main__":
    main()
