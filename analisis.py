"""
analisis.py - Lógica del analizador de URLs sospechosas.

IMPORTANTE: este programa NUNCA visita la URL. Solo analiza el texto.
Cada regla suma puntos de riesgo; el total (máximo 100) se convierte en
un nivel: BAJO, MEDIO o ALTO.

Uso rápido desde la terminal:
    python analisis.py "http://paypa1-seguro.top/login"
"""
import ipaddress
import re
import sys
from urllib.parse import urlparse

# ------------------------------------------------------------------
# Listas de apoyo (son ejemplos: se pueden ampliar)
# ------------------------------------------------------------------
ACORTADORES = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "cutt.ly", "rebrand.ly", "shorturl.at"}
TLD_SOSPECHOSOS = {"top", "xyz", "click", "tk", "ml", "ga", "cf", "gq", "work", "support", "loan", "icu", "buzz"}
SEGUNDO_NIVEL = {"com", "org", "net", "gob", "edu", "gov", "co"}  # para dominios como bcp.com.pe

# marca -> dominios oficiales
MARCAS = {
    "paypal": {"paypal.com"},
    "microsoft": {"microsoft.com", "live.com", "office.com", "outlook.com", "microsoftonline.com"},
    "google": {"google.com", "gmail.com", "youtube.com"},
    "facebook": {"facebook.com", "fb.com"},
    "instagram": {"instagram.com"},
    "whatsapp": {"whatsapp.com"},
    "apple": {"apple.com", "icloud.com"},
    "amazon": {"amazon.com"},
    "netflix": {"netflix.com"},
    "dhl": {"dhl.com"},
    "mercadolibre": {"mercadolibre.com", "mercadolibre.com.pe", "mercadopago.com"},
    "bbva": {"bbva.com", "bbva.pe"},
    "santander": {"santander.com"},
    "bcp": {"viabcp.com", "bcp.com.pe"},
    "interbank": {"interbank.pe"},
}

PALABRAS_URL = ["login", "signin", "verify", "verifica", "secure", "seguro", "account", "cuenta",
                "update", "actualiza", "password", "clave", "suspend", "confirm", "billing", "pago"]

MARCA = {"alerta": "[!]", "ok": "[✔]"}
RECOMENDACION = {
    "ALTO": "Recomendación: NO entres a este enlace ni escribas datos. Si lo recibiste por mensaje o correo, "
            "repórtalo y elimínalo. Si ya lo abriste y pusiste datos, cambia tus contraseñas y avisa a tu banco o a TI.",
    "MEDIO": "Recomendación: desconfía. Entra tú mismo al sitio oficial (escribiendo la dirección o desde tus "
             "favoritos) en lugar de usar este enlace.",
    "BAJO": "Recomendación: no se vieron señales fuertes, pero esto NO garantiza que sea seguro. "
            "Mantén la precaución.",
}


# ------------------------------------------------------------------
# Funciones auxiliares
# ------------------------------------------------------------------
def nivel_de(riesgo):
    if riesgo >= 55:
        return "ALTO"
    if riesgo >= 25:
        return "MEDIO"
    return "BAJO"


def dominio_principal(host):
    """'mail.bcp.com.pe' -> 'bcp.com.pe' ; 'a.b.evil.top' -> 'evil.top' (aproximación simple)."""
    partes = host.lower().strip(".").split(".")
    if len(partes) >= 3 and partes[-2] in SEGUNDO_NIVEL and len(partes[-1]) == 2:
        return ".".join(partes[-3:])
    return ".".join(partes[-2:])


def normalizar(texto):
    """Cambia letras 'parecidas' (paypa1 -> paypal, micr0soft -> microsoft)."""
    return texto.lower().translate(str.maketrans("0135", "oles")).replace("rn", "m").replace("vv", "w")


def menciona_marca(texto, marca):
    fichas = re.split(r"[^a-z0-9]+", texto.lower())
    return marca in fichas or (len(marca) >= 5 and marca in texto.lower())


def marca_imitada(texto, dominio_real):
    """Devuelve la marca que 'texto' menciona si el dominio real NO es el oficial."""
    for marca, oficiales in MARCAS.items():
        if dominio_real not in oficiales and menciona_marca(texto, marca):
            return marca
    return None


def imita_marca(host):
    principal = dominio_principal(host)
    return marca_imitada(host, principal) or marca_imitada(normalizar(host), principal)


def _resultado(hallazgos):
    riesgo = min(100, sum(puntos for _, puntos, _ in hallazgos))
    return {"riesgo": riesgo, "nivel": nivel_de(riesgo), "hallazgos": hallazgos}


# ------------------------------------------------------------------
# Análisis de la URL
# ------------------------------------------------------------------
def analizar_url(url):
    """Analiza una URL y devuelve {'riesgo', 'nivel', 'hallazgos'}."""
    url = url.strip()
    hallazgos = []  # cada hallazgo: (tipo, puntos, texto)

    def alerta(puntos, texto):
        hallazgos.append(("alerta", puntos, texto))

    tiene_esquema = "://" in url
    try:
        p = urlparse(url if tiene_esquema else "//" + url)
        host = (p.hostname or "").lower()
        puerto = p.port
    except ValueError:
        alerta(20, "La URL está mal formada (no se pudo leer).")
        return _resultado(hallazgos)
    if not host:
        alerta(20, "No se pudo identificar el dominio de la URL.")
        return _resultado(hallazgos)

    # 1. Protocolo
    if p.scheme == "http":
        alerta(10, "No usa HTTPS: la conexión no va cifrada.")
    elif p.scheme == "https":
        hallazgos.append(("ok", 0, "Usa HTTPS (cifra la conexión, pero eso no prueba que el sitio sea legítimo)."))

    # 2. Truco del arroba: http://banco.com@sitio-malo.top
    if "@" in p.netloc:
        alerta(25, "Contiene '@': lo que va antes del @ es solo un usuario; el destino real es " + host + ".")

    # 3. IP en lugar de dominio
    try:
        ipaddress.ip_address(host)
        es_ip = True
        alerta(25, "Usa una dirección IP en lugar de un nombre de dominio.")
    except ValueError:
        es_ip = False

    # 4. Caracteres engañosos (homógrafos)
    if "xn--" in host:
        alerta(25, "Dominio en punycode (xn--): puede esconder letras que imitan a otras.")
    elif any(ord(c) > 127 for c in host):
        alerta(25, "El dominio tiene caracteres no ASCII que pueden imitar letras normales.")

    # 5. Acortadores y extensiones de riesgo
    if dominio_principal(host) in ACORTADORES:
        alerta(15, "Es un acortador de enlaces: no se ve el destino real.")
    if host.split(".")[-1] in TLD_SOSPECHOSOS:
        alerta(15, f"Termina en .{host.split('.')[-1]}, una extensión muy usada en phishing.")

    # 6. Estructura del dominio
    if len(host.split(".")) > 4:
        alerta(10, "Demasiados subdominios (el dominio real es siempre lo último antes de la extensión).")
    if host.count("-") >= 3:
        alerta(10, "Muchos guiones en el dominio.")

    # 7. Imitación de marcas
    if not es_ip:
        marca = imita_marca(host)
        if marca:
            alerta(30, f"Parece imitar a «{marca}», pero el dominio real es «{dominio_principal(host)}».")

    # 8. Palabras sensibles y otros detalles
    encontradas = [w for w in PALABRAS_URL if w in url.lower()]
    if encontradas:
        alerta(min(15, 5 * len(encontradas)), "Palabras sensibles en la URL: " + ", ".join(encontradas[:5]))
    if puerto not in (None, 80, 443):
        alerta(10, f"Usa un puerto poco común ({puerto}).")
    if len(url) > 100:
        alerta(5, "URL muy larga (suelen esconder el destino).")
    if re.search(r"https?://", url[8:], re.I):
        alerta(10, "Contiene otra URL dentro (posible redirección).")

    if not any(tipo == "alerta" for tipo, _, _ in hallazgos):
        hallazgos.append(("ok", 0, "No se detectaron señales de alerta (esto no garantiza que sea segura)."))
    return _resultado(hallazgos)


# ------------------------------------------------------------------
# Reporte en texto
# ------------------------------------------------------------------
def reporte_url(url, res):
    lineas = ["=== ANÁLISIS DE URL ===", f"URL: {url}", f"Riesgo: {res['riesgo']}/100 ({res['nivel']})", ""]
    for tipo, puntos, texto in res["hallazgos"]:
        lineas.append(f"{MARCA[tipo]} {texto}" + (f" (+{puntos})" if puntos else ""))
    lineas += ["", RECOMENDACION[res["nivel"]]]
    return "\n".join(lineas)


# ------------------------------------------------------------------
# Uso desde la terminal
# ------------------------------------------------------------------
if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if len(sys.argv) == 2:
        print(reporte_url(sys.argv[1], analizar_url(sys.argv[1])))
    else:
        print('Uso: python analisis.py "http://sitio-sospechoso.top/login"')
