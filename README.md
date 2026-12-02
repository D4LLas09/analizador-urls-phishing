# Analizador de URLs sospechosas

Herramienta de escritorio desarrollada en **Python + Tkinter** para detectar posibles enlaces de phishing mediante análisis estático de URLs. Recibe una dirección web, evalúa señales de riesgo y devuelve un **puntaje de 0 a 100**, un **nivel de riesgo** (`BAJO`, `MEDIO` o `ALTO`) y la explicación detallada de cada hallazgo.

> **Seguridad ante todo:** esta herramienta **nunca visita la URL ni descarga contenido**. Solo analiza la estructura y el texto del enlace de forma local.

<!-- Agrega aquí 2 o 3 capturas de pantalla de la aplicación -->

## Cómo usarla

### Requisitos
* **Python 3.8** o superior.
* No requiere instalar dependencias ni paquetes externos.

### Ejecución

```bash
python app.py                                          # Inicia la interfaz gráfica
python analisis.py "[http://paypa1-seguro.top/login](http://paypa1-seguro.top/login)"    # Analiza una URL desde la terminal
python -m unittest -v                                  # Ejecuta las pruebas unitarias
