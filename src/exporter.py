import json
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


def _formatear_hoja(ws) -> None:
    """Aplica encabezados corporativos, filtros y autoajuste de columnas."""
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")
    header_font = Font(color="FFFFFF", bold=True)

    for cell in ws[1]:
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    ws.freeze_panes = "A2"
    if ws.max_column > 0 and ws.max_row > 0:
        ws.auto_filter.ref = ws.dimensions

    for col_idx in range(1, ws.max_column + 1):
        letra = get_column_letter(col_idx)
        max_len = 0
        for row in range(1, ws.max_row + 1):
            valor = ws.cell(row=row, column=col_idx).value
            if valor is not None:
                max_len = max(max_len, len(str(valor)))
        ws.column_dimensions[letra].width = min(max(max_len + 4, 14), 60)


def exportar_excel(datos: list[dict], ruta_salida: Path) -> Path:
    """Exporta los datos a Excel con hoja de detalle y resumen por autor."""
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)

    df_registros = pd.DataFrame(datos)
    if not df_registros.empty:
        df_resumen = (
            df_registros.groupby("autor", as_index=False)
            .agg(
                cantidad_registros=("texto", "count"),
                total_tags=("cantidad_tags", "sum"),
            )
            .sort_values(by=["cantidad_registros", "total_tags"], ascending=False)
        )
    else:
        df_resumen = pd.DataFrame(columns=["autor", "cantidad_registros", "total_tags"])

    with pd.ExcelWriter(ruta_salida, engine="openpyxl") as writer:
        df_registros.to_excel(writer, sheet_name="Registros", index=False)
        df_resumen.to_excel(writer, sheet_name="Resumen_Autores", index=False)

        _formatear_hoja(writer.sheets["Registros"])
        _formatear_hoja(writer.sheets["Resumen_Autores"])

    return ruta_salida


def exportar_json(datos: list[dict], ruta_salida: Path) -> Path:
    """Exporta los registros limpios a un archivo JSON legible en UTF-8."""
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    with ruta_salida.open("w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    return ruta_salida


def exportar_datos(
    datos: list[dict],
    formato: str = "ambos",
    carpeta_salida: Path = Path("output"),
    nombre_base: str = "resultados_js",
) -> list[Path]:
    """Exporta en Excel, JSON o ambos formatos según la configuración."""
    archivos_generados: list[Path] = []

    if formato in ("excel", "ambos"):
        archivos_generados.append(
            exportar_excel(datos, carpeta_salida / f"{nombre_base}.xlsx")
        )

    if formato in ("json", "ambos"):
        archivos_generados.append(
            exportar_json(datos, carpeta_salida / f"{nombre_base}.json")
        )

    return archivos_generados