import csv
import datetime as dt
import json
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import buscar  # noqa: E402
import diario  # noqa: E402


class ModalidadTests(unittest.TestCase):
    def test_lever_normaliza_indicadores_explicitos_y_conserva_el_original(self):
        casos = (
            ("remote", "remoto"),
            ("hybrid", "hibrido"),
            ("on-site", "presencial"),
            ("onsite", "desconocido"),
            ("not-a-documented-value", "desconocido"),
        )
        for original, esperada in casos:
            with self.subTest(workplace_type=original):
                respuesta = [
                    {
                        "text": "IT Support",
                        "workplaceType": original,
                        "categories": {"location": "Buenos Aires"},
                        "createdAt": 0,
                    }
                ]
                with patch.object(buscar, "json_de", return_value=respuesta):
                    oferta = next(buscar.desde_lever("acme", []))

                self.assertEqual(oferta["modalidad"], esperada)
                self.assertEqual(oferta["modalidad_fuente"], original)
                self.assertEqual(oferta["ubicacion"], "Buenos Aires")

    def test_lever_no_infiere_modalidad_desde_ubicacion(self):
        respuesta = [
            {
                "text": "IT Support",
                "categories": {"location": "Remote - Buenos Aires"},
                "createdAt": 0,
            }
        ]
        with patch.object(buscar, "json_de", return_value=respuesta):
            oferta = next(buscar.desde_lever("acme", []))

        self.assertEqual(oferta["modalidad"], "desconocido")
        self.assertIsNone(oferta["modalidad_fuente"])

    def test_lever_modalidad_no_cambia_elegibilidad_con_filtros_publicos(self):
        config = json.loads((ROOT / "config.example.json").read_text(encoding="utf-8"))
        filtros_publicos = config["filtros"]
        respuesta = [
            {
                "text": "IT Support",
                "workplaceType": "remote",
                "categories": {},
                "createdAt": 0,
                "hostedUrl": "https://example.com/jobs/it-support",
            }
        ]
        with patch.object(buscar, "json_de", return_value=respuesta):
            oferta = next(buscar.desde_lever("acme", []))

        with (
            patch.object(buscar, "PUESTO_SI", re.compile(r"support", re.I)),
            patch.object(buscar, "PUESTO_NO", re.compile(r"senior", re.I)),
            patch.object(
                buscar, "LUGAR_SI", re.compile(filtros_publicos["lugar_si"], re.I)
            ),
            patch.object(
                buscar, "LUGAR_GLOBAL", re.compile(filtros_publicos["lugar_global"], re.I)
            ),
            patch.object(
                buscar, "LUGAR_NO", re.compile(filtros_publicos["lugar_no"], re.I)
            ),
        ):
            f = {
                "dias": 30,
                "anos_max": 5,
                "anos_min": 0,
                "palabras_si": [],
                "palabras_no": None,
            }
            resultado_actual = buscar.motivo_de_rechazo(
                oferta, dt.date(2026, 12, 17), f
            )
            oferta_como_antes = {**oferta, "ubicacion": "remote"}
            resultado_anterior = buscar.motivo_de_rechazo(
                oferta_como_antes, dt.date(2026, 12, 17), f
            )

        self.assertEqual(oferta["modalidad"], "remoto")
        self.assertEqual(oferta["ubicacion"], "")
        self.assertEqual(resultado_actual, "ubicacion")
        self.assertEqual(resultado_actual, resultado_anterior)

    def test_getonbrd_usa_solo_remote_modality_y_conserva_el_original(self):
        respuesta = {
            "data": [
                {
                    "attributes": {
                        "countries": [],
                        "remote_modality": "fully_remote",
                        "seniority": {"data": {"id": buscar.F["getonbrd_seniority_max"]}},
                        "title": "IT Support",
                        "company": {"data": {"attributes": {"name": "Acme"}}},
                        "description": "",
                        "functions": "",
                        "published_at": 0,
                    },
                    "links": {"public_url": "https://example.com/jobs/it-support"},
                }
            ]
        }
        with patch.object(buscar, "json_de", side_effect=[respuesta, {"data": []}]):
            oferta = next(buscar.desde_getonbrd("it support", []))

        self.assertEqual(oferta["modalidad"], "remoto")
        self.assertEqual(oferta["modalidad_fuente"], "fully_remote")

    def test_getonbrd_no_infiere_modalidad_desde_pais(self):
        respuesta = {
            "data": [
                {
                    "attributes": {
                        "countries": [buscar.PAIS],
                        "seniority": {"data": {"id": buscar.F["getonbrd_seniority_max"]}},
                        "title": "IT Support",
                        "company": {"data": {"attributes": {"name": "Acme"}}},
                        "description": "",
                        "functions": "",
                        "published_at": 0,
                    },
                    "links": {"public_url": "https://example.com/jobs/it-support"},
                }
            ]
        }
        with patch.object(buscar, "json_de", side_effect=[respuesta, {"data": []}]):
            oferta = next(buscar.desde_getonbrd("it support", []))

        self.assertEqual(oferta["modalidad"], "desconocido")
        self.assertIsNone(oferta["modalidad_fuente"])

    def test_diario_persiste_modalidad_canonica_y_fuente(self):
        casos = (
            ("remoto", "fully_remote", True, "remoto", "fully_remote"),
            ("hibrido", "hybrid", True, "hibrido", "hybrid"),
            ("presencial", "onsite", True, "presencial", "onsite"),
            (
                "desconocido",
                "not-a-documented-value",
                True,
                "desconocido",
                "not-a-documented-value",
            ),
            ("desconocido", None, True, "desconocido", ""),
            ("desconocido", 0, True, "desconocido", "0"),
            ("desconocido", False, True, "desconocido", "False"),
            ("desconocido", "", True, "desconocido", ""),
            ([], None, True, "desconocido", ""),
            ({}, None, True, "desconocido", ""),
            (7, None, True, "desconocido", ""),
            (None, None, True, "desconocido", ""),
            ("desconocido", None, False, "desconocido", ""),
        )
        for (
            modalidad,
            modalidad_fuente,
            incluir_modalidad,
            esperada,
            fuente_esperada,
        ) in casos:
            with self.subTest(modalidad=modalidad, modalidad_fuente=modalidad_fuente):
                with tempfile.TemporaryDirectory() as temporal:
                    raiz = Path(temporal)
                    csv_path = raiz / "ofertas.csv"
                    postulaciones = raiz / "postulaciones"
                    candidato = {
                        "fuente": "test",
                        "empresa": "Acme",
                        "puesto": "IT Support",
                        "ubicacion": "Buenos Aires",
                        "url": "https://example.com/jobs/it-support",
                        "fecha": "",
                        "extracto": "Soporte de equipos y aplicaciones.",
                        "emails": [],
                        "modalidad_fuente": modalidad_fuente,
                    }
                    if incluir_modalidad:
                        candidato["modalidad"] = modalidad

                    with (
                        patch.object(diario, "POSTULACIONES", postulaciones),
                        patch.object(diario, "buscar", return_value=[candidato]),
                        patch.object(diario, "cargar_env"),
                        patch.object(diario.ofertas, "CSV_DEFECTO", csv_path),
                        patch.object(sys, "argv", ["diario.py"]),
                    ):
                        diario.main()

                    filas = diario.ofertas.leer(csv_path)
                    self.assertEqual(len(filas), 1)
                    self.assertEqual(filas[0]["modalidad"], esperada)
                    self.assertEqual(filas[0]["modalidad_fuente"], fuente_esperada)

    def test_normalizar_modalidad_rechaza_tipos_no_string(self):
        for valor in ([], {}, 7, None):
            with self.subTest(valor=valor):
                self.assertEqual(
                    diario.ofertas.normalizar_modalidad(valor), "desconocido"
                )

    def test_csv_anterior_sigue_leyendose_y_escribiendose(self):
        with tempfile.TemporaryDirectory() as temporal:
            csv_path = Path(temporal) / "ofertas.csv"
            campos_anteriores = [
                campo for campo in diario.ofertas.CAMPOS
                if campo != "modalidad_fuente"
            ]
            fila = {campo: "" for campo in campos_anteriores}
            fila.update(
                fecha="2026-12-17",
                empresa="Acme",
                puesto="IT Support",
                modalidad="Remoto",
                url="https://example.com/jobs/it-support",
                estado="nueva",
            )
            with csv_path.open("w", encoding="utf-8-sig", newline="") as archivo:
                writer = csv.DictWriter(archivo, fieldnames=campos_anteriores)
                writer.writeheader()
                writer.writerow(fila)

            filas = diario.ofertas.leer(csv_path)
            self.assertEqual(filas[0]["modalidad"], "Remoto")
            self.assertEqual(filas[0].get("modalidad_fuente", ""), "")
            diario.ofertas.escribir(csv_path, filas)
            filas_releidas = diario.ofertas.leer(csv_path)
            self.assertEqual(filas_releidas[0]["modalidad"], "Remoto")
            self.assertEqual(filas_releidas[0]["modalidad_fuente"], "")


if __name__ == "__main__":
    unittest.main()
