import logging
from datetime import datetime
from pathlib import Path

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import sync_playwright

logger = logging.getLogger(__name__)

URL_BASE = "https://quotes.toscrape.com/js/"


def _guardar_captura_error(page, carpeta_screenshots: Path, etiqueta: str) -> Path:
    """Guarda una captura completa de la pantalla cuando ocurre un fallo."""
    carpeta_screenshots.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ruta = carpeta_screenshots / f"error_{etiqueta}_{timestamp}.png"
    page.screenshot(path=str(ruta), full_page=True)
    logger.info("Captura de error guardada en: %s", ruta)
    return ruta


def scrapear_sitio_dinamico(
    url: str = URL_BASE,
    max_paginas: int = 3,
    visible: bool = False,
    timeout_ms: int = 15000,
    carpeta_screenshots: Path = Path("screenshots"),
) -> list[dict]:
    """
    Navega un sitio renderizado con JavaScript usando Playwright,
    recorre la paginación haciendo clic y extrae los registros.
    """
    resultados: list[dict] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=not visible)
        context = browser.new_context(viewport={"width": 1280, "height": 800})
        page = context.new_page()
        page.set_default_timeout(timeout_ms)

        try:
            logger.info("Abriendo navegador (visible=%s) en %s", visible, url)
            page.goto(url, wait_until="domcontentloaded")

            for num_pagina in range(1, max_paginas + 1):
                # Espera explícita a que JavaScript inyecte las tarjetas en el DOM
                page.wait_for_selector("div.quote", state="visible")

                tarjetas = page.locator("div.quote")
                total_tarjetas = tarjetas.count()
                logger.info("Página %d: %d elementos detectados.", num_pagina, total_tarjetas)

                for i in range(total_tarjetas):
                    tarjeta = tarjetas.nth(i)
                    texto = tarjeta.locator("span.text").inner_text().strip().strip("“”")
                    autor = tarjeta.locator("small.author").inner_text().strip()
                    tags = tarjeta.locator("div.tags a.tag").all_inner_texts()

                    resultados.append(
                        {
                            "pagina": num_pagina,
                            "autor": autor,
                            "texto": texto,
                            "tags": ", ".join(t.strip() for t in tags),
                            "cantidad_tags": len(tags),
                        }
                    )

                if num_pagina == max_paginas:
                    break

                boton_siguiente = page.locator("li.next a")
                if boton_siguiente.count() == 0:
                    logger.info("No hay más páginas disponibles.")
                    break

                boton_siguiente.click()
                page.wait_for_load_state("networkidle")

        except PlaywrightTimeoutError as e:
            logger.error("Timeout esperando contenido dinámico: %s", e)
            _guardar_captura_error(page, carpeta_screenshots, "timeout")
        except Exception as e:
            logger.error("Error inesperado durante el scraping: %s", e)
            _guardar_captura_error(page, carpeta_screenshots, "inesperado")
        finally:
            browser.close()

    return resultados