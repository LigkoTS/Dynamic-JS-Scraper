import argparse
import logging
from pathlib import Path

from src.exporter import exportar_datos
from src.scraper import URL_BASE, scrapear_sitio_dinamico


def configurar_logs() -> None:
    Path("logs").mkdir(exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler("logs/scraper_js.log", encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )


def parsear_argumentos() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Scraper con Playwright para sitios dinámicos renderizados con JavaScript."
    )
    parser.add_argument(
        "--url",
        type=str,
        default=URL_BASE,
        help="URL inicial a extraer.",
    )
    parser.add_argument(
        "--max-paginas",
        type=int,
        default=3,
        help="Número máximo de páginas a recorrer (default: 3).",
    )
    parser.add_argument(
        "--visible",
        action="store_true",
        help="Abre Chromium en modo visible (por defecto corre en segundo plano).",
    )
    parser.add_argument(
        "--formato",
        choices=["excel", "json", "ambos"],
        default="ambos",
        help="Formato de exportación de salida (default: ambos).",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=Path("output"),
        help="Carpeta donde se guardarán los archivos exportados (default: output).",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=15000,
        help="Tiempo máximo de espera en milisegundos (default: 15000).",
    )
    return parser.parse_args()


def main() -> None:
    args = parsear_argumentos()
    configurar_logs()

    logging.info("Iniciando scraping dinámico (max_paginas=%d, formato=%s)", args.max_paginas, args.formato)
    datos = scrapear_sitio_dinamico(
        url=args.url,
        max_paginas=args.max_paginas,
        visible=args.visible,
        timeout_ms=args.timeout,
    )

    if not datos:
        logging.warning("No se extrajeron registros. Revisa logs/scraper_js.log o screenshots/.")
        return

    archivos = exportar_datos(
        datos=datos,
        formato=args.formato,
        carpeta_salida=args.salida,
    )
    rutas = ", ".join(str(a) for a in archivos)
    logging.info("Proceso finalizado | Registros: %d | Archivos: %s", len(datos), rutas)


if __name__ == "__main__":
    main()