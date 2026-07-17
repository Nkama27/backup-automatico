"""Interfaz gráfica del backup automático (Tkinter, sin dependencias extra).

    python gui.py
"""
import os
import threading
import tkinter as tk
from tkinter import filedialog, ttk

from backup_core import crear_backup, limpiar_backups_antiguos


class BackupApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Backup Automático")
        self.geometry("640x500")
        self.minsize(560, 420)

        self.origen_var = tk.StringVar()
        self.destino_var = tk.StringVar(value=os.path.abspath("./backups"))
        self.mantener_var = tk.IntVar(value=5)

        self._build_ui()

    def _build_ui(self):
        frm = ttk.Frame(self, padding=10)
        frm.pack(fill="x")
        frm.columnconfigure(0, weight=1)

        ttk.Label(frm, text="Carpeta a respaldar:").grid(row=0, column=0, sticky="w")
        ttk.Entry(frm, textvariable=self.origen_var).grid(row=1, column=0, sticky="ew")
        ttk.Button(frm, text="Elegir...", command=self._elegir_origen).grid(row=1, column=1, padx=(6, 0))

        ttk.Label(frm, text="Carpeta destino:").grid(row=2, column=0, sticky="w", pady=(10, 0))
        ttk.Entry(frm, textvariable=self.destino_var).grid(row=3, column=0, sticky="ew")
        ttk.Button(frm, text="Elegir...", command=self._elegir_destino).grid(row=3, column=1, padx=(6, 0))

        frm2 = ttk.Frame(self, padding=(10, 0))
        frm2.pack(fill="x")
        ttk.Label(frm2, text="Backups a conservar:").pack(side="left")
        ttk.Spinbox(frm2, from_=0, to=100, textvariable=self.mantener_var, width=5).pack(side="left", padx=(6, 0))
        ttk.Label(frm2, text="(0 = no borrar ninguno)", foreground="#666").pack(side="left", padx=(6, 0))

        self.run_btn = ttk.Button(self, text="Ejecutar backup", command=self._on_run)
        self.run_btn.pack(pady=(10, 6))

        self.progress = ttk.Progressbar(self, mode="indeterminate")
        self.progress.pack(fill="x", padx=10)

        self.log_text = tk.Text(self, height=14, state="disabled", wrap="word")
        self.log_text.pack(fill="both", expand=True, padx=10, pady=10)

    def _elegir_origen(self):
        ruta = filedialog.askdirectory(title="Selecciona la carpeta a respaldar")
        if ruta:
            self.origen_var.set(ruta)

    def _elegir_destino(self):
        ruta = filedialog.askdirectory(title="Selecciona la carpeta destino")
        if ruta:
            self.destino_var.set(ruta)

    def _log(self, mensaje):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", mensaje + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def _on_run(self):
        origen = self.origen_var.get().strip()
        destino = self.destino_var.get().strip() or "./backups"
        mantener = self.mantener_var.get()

        if not origen:
            self._log("Error: elige una carpeta a respaldar primero.")
            return

        self.run_btn.configure(state="disabled")
        self.progress.start(12)
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

        threading.Thread(target=self._run_backup, args=(origen, destino, mantener), daemon=True).start()

    def _run_backup(self, origen, destino, mantener):
        def progreso(msg):
            self.after(0, self._log, msg)

        ruta = crear_backup(origen, destino, on_progress=progreso)
        if ruta and mantener > 0:
            limpiar_backups_antiguos(destino, mantener=mantener, on_progress=progreso)

        def finalizar():
            self.progress.stop()
            self.run_btn.configure(state="normal")
            self._log("\n✔ Backup completado exitosamente." if ruta else "\n✘ El backup no se pudo completar.")

        self.after(0, finalizar)


if __name__ == "__main__":
    BackupApp().mainloop()
