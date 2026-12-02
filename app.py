"""
app.py - Interfaz gráfica del analizador de URLs.

Uso:  python app.py
"""
import tkinter as tk
from datetime import datetime
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

import analisis

COLORES = {"BAJO": "#1a7f37", "MEDIO": "#bf8700", "ALTO": "#cf222e"}

# URLs ficticias para probar la aplicación
EJEMPLOS = [
    "https://www.google.com/",
    "http://paypa1-seguro.top/login",
    "https://mail.google.com.verificar-cuenta.xyz/signin",
    "http://192.168.10.5:8080/banco/login",
    "https://www.viabcp.com@sitio-malo.click/",
    "https://xn--pypal-4ve.com/",
    "https://bit.ly/3abcDEF",
]


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Analizador de URLs sospechosas")
        self.geometry("780x560")
        self.minsize(600, 420)
        self.reporte = ""

        marco = ttk.Frame(self, padding=12)
        marco.pack(fill="both", expand=True)

        ttk.Label(marco, text="Pega la URL sospechosa (no se abre ni se visita):").pack(anchor="w")
        fila = ttk.Frame(marco)
        fila.pack(fill="x", pady=6)
        self.entrada = ttk.Entry(fila)
        self.entrada.pack(side="left", fill="x", expand=True)
        self.entrada.bind("<Return>", lambda e: self.analizar())
        ttk.Button(fila, text="Analizar", command=self.analizar).pack(side="left", padx=(6, 0))

        fila2 = ttk.Frame(marco)
        fila2.pack(fill="x", pady=(0, 6))
        ttk.Label(fila2, text="O prueba un ejemplo:").pack(side="left")
        self.combo = ttk.Combobox(fila2, values=EJEMPLOS, state="readonly", width=55)
        self.combo.pack(side="left", padx=6)
        self.combo.bind("<<ComboboxSelected>>", self.usar_ejemplo)

        self.etiqueta = tk.Label(marco, text="Aún no hay análisis", font=("Segoe UI", 13, "bold"),
                                 fg="white", bg="#6e7781", pady=6)
        self.etiqueta.pack(fill="x")

        self.texto = ScrolledText(marco, wrap="word", font=("Consolas", 10), state="disabled")
        self.texto.pack(fill="both", expand=True, pady=6)
        self.texto.tag_configure("alerta", foreground="#cf222e")
        self.texto.tag_configure("ok", foreground="#1a7f37")
        self.texto.tag_configure("titulo", font=("Consolas", 10, "bold"))

        ttk.Button(marco, text="Guardar reporte…", command=self.guardar).pack(anchor="e")

    def usar_ejemplo(self, _evento=None):
        self.entrada.delete(0, "end")
        self.entrada.insert(0, self.combo.get())
        self.analizar()

    def analizar(self):
        url = self.entrada.get().strip()
        if not url:
            messagebox.showwarning("Falta la URL", "Escribe o pega una URL.")
            return
        resultado = analisis.analizar_url(url)
        self.reporte = analisis.reporte_url(url, resultado)
        self.etiqueta.config(text=f"Riesgo: {resultado['riesgo']}/100  —  {resultado['nivel']}",
                             bg=COLORES[resultado["nivel"]])
        self.texto.config(state="normal")
        self.texto.delete("1.0", "end")
        for linea in self.reporte.splitlines():
            if linea.startswith("[!]"):
                tag = "alerta"
            elif linea.startswith("[✔]"):
                tag = "ok"
            elif linea.startswith("==="):
                tag = "titulo"
            else:
                tag = ""
            self.texto.insert("end", linea + "\n", (tag,) if tag else ())
        self.texto.config(state="disabled")

    def guardar(self):
        if not self.reporte:
            messagebox.showinfo("Sin reporte", "Primero analiza una URL.")
            return
        ruta = filedialog.asksaveasfilename(
            defaultextension=".txt", filetypes=[("Texto", "*.txt")],
            initialfile=f"reporte_url_{datetime.now():%Y%m%d_%H%M}.txt")
        if ruta:
            with open(ruta, "w", encoding="utf-8") as f:
                f.write(self.reporte)


if __name__ == "__main__":
    App().mainloop()
