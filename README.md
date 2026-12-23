
# Dynamic-JS-Scraper

Scraper en Python con Playwright diseñado para sitios renderizados dinámicamente con JavaScript y paginación interactiva, donde herramientas tradicionales como `requests` y `BeautifulSoup` no logran leer el contenido.

Automatiza un navegador Chromium en modo headless o visible, espera a que los elementos se inyecten en el DOM, captura la pantalla automáticamente ante errores o timeouts y exporta los datos en Excel formateado y JSON.

## Qué hace

- Navega sitios con carga dinámica en JavaScript usando esperas explícitas (`wait_for_selector` y `networkidle`) y clics reales en paginación.
- Permite alternar entre ejecución en segundo plano (headless) y modo visible (`--visible`) para depuración o demostraciones.
- Guarda automáticamente una captura de pantalla completa en `screenshots/` si ocurre un timeout o error inesperado.
- Exporta los resultados en formato dual configurable (`excel`, `json` o `ambos`):
  - Excel (`.xlsx`) con estilos corporativos, filtros automáticos y dos hojas: `Registros` y `Resumen_Autores`.
  - JSON (`.json`) estructurado en UTF-8 listo para consumo por APIs o integraciones.
- Registra el detalle de cada corrida en `logs/scraper_js.log`.

## Resultados

### Reporte formateado en Excel

![Reporte de registros en Excel](docs/registro_excel.png)

### Salida estructurada en JSON

![Salida de datos en formato JSON](docs/salida_json.png)

## Estructura

- `main.py`: punto de entrada, argumentos CLI (`argparse`) y configuración de logs.
- `src/scraper.py`: automatización con Playwright, manejo de paginación y capturas automáticas ante errores.
- `src/exporter.py`: generación de reportes en Excel (`pandas` + `openpyxl`) y exportación a JSON.

## Configuración y uso

1. Clona el repositorio y crea el entorno virtual:

   ```bash
   git clone git@github.com:LigkoTS/Dynamic-JS-Scraper.git
   cd Dynamic-JS-Scraper
   python -m venv venv
   ```
