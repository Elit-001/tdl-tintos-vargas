"""Pruebas automatizadas de cierre integral y validación de entregables (Entrega E4).

Verifica con librería estándar pura (100% compatible con GitHub Actions Ubuntu):
1. Existencia, firma binaria %PDF, tamaño y páginas múltiples en docs/reporte-final.pdf.
2. Existencia e integridad de diapositivas (.pdf y .pptx) y guion de 7 minutos.
3. Coherencia documental en docs/E4/ sin referencias obsoletas ni saltos CRLF.
4. Smoke test limpio de importación y ejecución de vistas_productor y motor_brokerage.
"""

import re
import zipfile
from pathlib import Path

import pandas as pd

from config import (
    ARCHIVO_ORO_ANALITICO,
    ARCHIVO_ORO_RUTAS_FLETE,
    RUTA_RAIZ,
)
from pipeline.motor_brokerage import (
    estimar_merma_transporte_pct,
    liquidar_pool_multiproductor,
    seleccionar_vehiculo_optimo,
)
from tablero.vistas_productor import (
    generar_semaforo_cosecha,
    obtener_cotizacion_actual_plaza,
)

PATRON_PAGINA_PDF = re.compile(rb"/Type\s*/Page\b")
TERMINOS_HEREDADOS_OBSOLETOS: tuple[str, ...] = (
    "Chedraui Puerto Manzanillo",
    "Empacadora San José",
    "Limones Prolim",
)


def test_reporte_ejecutivo_pdf_valido_y_multipagina() -> None:
    """Comprueba que docs/reporte-final.pdf exista, sea %PDF válido y tenga >= 6 páginas."""
    ruta_pdf = RUTA_RAIZ / "docs" / "reporte-final.pdf"
    assert ruta_pdf.exists(), "Falta el Reporte Técnico Ejecutivo docs/reporte-final.pdf"
    datos = ruta_pdf.read_bytes()
    assert datos.startswith(b"%PDF-"), "El archivo no posee encabezado binario %PDF válido"
    assert b"%%EOF" in datos[-1024:], "El PDF no cierra correctamente con %%EOF"
    assert len(datos) > 80_000, "El PDF ejecutivo parece vacío o sin gráficas incrustadas"

    num_paginas = len(PATRON_PAGINA_PDF.findall(datos))
    assert num_paginas >= 6, f"Se esperaban >= 6 páginas en reporte-final.pdf y hay {num_paginas}"


def test_paquete_presentacion_y_guion_demo_day() -> None:
    """Valida diapositivas PDF/PPTX (9 slides) y guion cronometrado de 7 minutos."""
    carpeta_pres = RUTA_RAIZ / "docs" / "presentaciones"
    ruta_slides_pdf = carpeta_pres / "presentacion_demo_day.pdf"
    ruta_slides_pptx = carpeta_pres / "presentacion_demo_day.pptx"
    ruta_guion = carpeta_pres / "guion_pitch_7min.md"

    assert ruta_slides_pdf.exists(), "Falta docs/presentaciones/presentacion_demo_day.pdf"
    bytes_pdf = ruta_slides_pdf.read_bytes()
    assert bytes_pdf.startswith(b"%PDF-")
    n_slides_pdf = len(PATRON_PAGINA_PDF.findall(bytes_pdf))
    assert 8 <= n_slides_pdf <= 10, f"Diapositivas PDF fuera de rango (8-10): {n_slides_pdf}"

    assert ruta_slides_pptx.exists(), "Falta docs/presentaciones/presentacion_demo_day.pptx"
    with zipfile.ZipFile(ruta_slides_pptx, "r") as zf:
        slides_xml = [n for n in zf.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
        assert 8 <= len(slides_xml) <= 10, f"Slides PPTX fuera de rango: {len(slides_xml)}"

    assert ruta_guion.exists(), "Falta docs/presentaciones/guion_pitch_7min.md"
    texto_guion = ruta_guion.read_text(encoding="utf-8")
    assert "07:00" in texto_guion or "7:00" in texto_guion
    assert "Carlos" in texto_guion and "Oliver" in texto_guion
    assert "Plan B" in texto_guion


def test_documentos_cierre_e4_sin_etiquetas_obsoletas_ni_crlf() -> None:
    """Verifica existencia, formato LF y ausencia de términos obsoletos en cierre E4."""
    archivos_e4: list[Path] = [
        RUTA_RAIZ / "docs" / "E4" / "ENTREGA.md",
        RUTA_RAIZ / "docs" / "E4" / "reporte_inteligencia.md",
        RUTA_RAIZ / "docs" / "E4" / "reporte_tecnico.md",
        RUTA_RAIZ / "docs" / "relatoria-E4.md",
        RUTA_RAIZ / "docs" / "auditoria" / "auditoria-iso-E4.md",
    ]
    for ruta in archivos_e4:
        assert ruta.exists(), f"Falta documento oficial de cierre E4: {ruta}"
        crudo = ruta.read_bytes()
        assert b"\r\n" not in crudo, f"Saltos CRLF detectados en {ruta.name}"
        contenido = crudo.decode("utf-8")
        assert len(contenido) > 500, f"Documento incompleto: {ruta.name}"
        for obsoleto in TERMINOS_HEREDADOS_OBSOLETOS:
            assert obsoleto not in contenido, f"Etiqueta obsoleta '{obsoleto}' en {ruta.name}"


def test_smoke_importacion_vista_productor_y_motor_brokerage() -> None:
    """Ejecuta prueba funcional rápida sobre vistas_productor y motor_brokerage."""
    df_oro = pd.read_csv(ARCHIVO_ORO_ANALITICO)
    df_rutas = pd.read_csv(ARCHIVO_ORO_RUTAS_FLETE)

    precio_colima, fecha_rep = obtener_cotizacion_actual_plaza(
        df_oro, "Limón Mexicano", "Colima"
    )
    assert precio_colima > 0.0
    assert len(fecha_rep) >= 7

    tipo, titulo, detalle = generar_semaforo_cosecha(
        precio_colima, precio_colima * 1.10, 31.5, 0.0, "Tecomán"
    )
    assert tipo in {"warning", "success"}
    assert "CONSEJO" in titulo and "Tecomán" in detalle

    unidad = seleccionar_vehiculo_optimo(600.0)
    assert "Pickup" in str(unidad["vehiculo"])
    assert estimar_merma_transporte_pct(25.0, 32.0, False) > 0.0

    rutas_w = df_rutas[df_rutas["comprador_ancla"] == "Walmart Colima"]
    df_liq, res = liquidar_pool_multiproductor(
        [{"id_oferta": "T1", "municipio": "Tecomán", "calidad": "Primera", "kilos_ofrecidos": 200.0}],
        precio_colima,
        7.5,
        1200.0,
        rutas_w,
        31.0,
    )
    assert len(df_liq) == 1
    assert float(res["peso_consolidado_kg"]) == 200.0
