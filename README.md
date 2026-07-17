# Backup Automático

Herramienta en Python para respaldar una carpeta en un `.zip` con fecha y hora, con retención automática de copias antiguas. Disponible como script de línea de comandos (para automatizar con Task Scheduler / cron) y como interfaz gráfica de escritorio.

## Características

- Comprime cualquier carpeta en un `.zip` nombrado con fecha y hora (`backup_YYYY-MM-DD_HH-MM-SS.zip`).
- **Retención automática**: conserva solo los N backups más recientes y borra el resto.
- Seguro ante el caso común de que la carpeta destino esté dentro de la carpeta origen (no vuelve a empaquetar backups anteriores).
- Registro de logs a archivo (`backup.log`) para poder auditar corridas automáticas.
- Interfaz gráfica (Tkinter) además de la línea de comandos.

## Uso — línea de comandos

```bash
# Modo interactivo
python back_up.py

# No interactivo, para programar con Task Scheduler / cron
python back_up.py --origen "C:\ruta\a\respaldar" --destino "D:\backups" --mantener 5
```

## Uso — interfaz gráfica

```bash
python gui.py
```

## Estructura

- `backup_core.py` — lógica central (comprimir, retención). Sin dependencias externas.
- `back_up.py` — interfaz de línea de comandos.
- `gui.py` — interfaz gráfica (Tkinter).

## Requisitos

Solo la librería estándar de Python (3.9+). No requiere instalar dependencias.
