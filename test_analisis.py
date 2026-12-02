"""
Pruebas automáticas del analizador. Ejecutar con:
    python -m unittest -v
"""
import unittest

import analisis


class PruebasDominio(unittest.TestCase):
    def test_dominio_simple(self):
        self.assertEqual(analisis.dominio_principal("mail.google.com"), "google.com")

    def test_dominio_con_segundo_nivel(self):
        self.assertEqual(analisis.dominio_principal("www.bcp.com.pe"), "bcp.com.pe")


class PruebasUrl(unittest.TestCase):
    def test_url_normal_es_bajo(self):
        self.assertEqual(analisis.analizar_url("https://www.google.com/")["nivel"], "BAJO")

    def test_ip_con_http_es_medio_o_mas(self):
        self.assertGreaterEqual(analisis.analizar_url("http://192.168.1.10/login")["riesgo"], 25)

    def test_imitacion_de_marca_es_alto(self):
        self.assertEqual(analisis.analizar_url("http://paypa1-seguro.top/login")["nivel"], "ALTO")

    def test_subdominio_engañoso_es_alto(self):
        self.assertEqual(analisis.analizar_url("https://mail.google.com.verificar-cuenta.xyz/signin")["nivel"], "ALTO")

    def test_truco_del_arroba(self):
        self.assertGreaterEqual(analisis.analizar_url("https://www.google.com@sitio-malo.top/")["riesgo"], 25)

    def test_punycode(self):
        self.assertGreaterEqual(analisis.analizar_url("https://xn--pypal-4ve.com")["riesgo"], 25)

    def test_acortador_suma_puntos(self):
        self.assertGreater(analisis.analizar_url("https://bit.ly/abc")["riesgo"], 0)

    def test_url_vacia_no_rompe(self):
        self.assertGreater(analisis.analizar_url("")["riesgo"], 0)


if __name__ == "__main__":
    unittest.main()
