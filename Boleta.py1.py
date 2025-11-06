import flet as ft
import csv
from pathlib import Path
from datetime import datetime

def main(page: ft.Page):
    page.title = "Boleta de calificaciones"
    page.bgcolor = "purple"
    page.window_width = 1600
    page.window_height = 600
    page.scroll = ft.ScrollMode.ADAPTIVE

    snack_bar = ft.SnackBar(content=ft.Text(""), duration=3000)
    page.overlay.append(snack_bar)

    def mostrar_snackbar(texto: str, color):
        snack_bar.content = ft.Text(texto, color=ft.Colors.WHITE)
        snack_bar.bgcolor = color
        snack_bar.open = True
        page.update()

    # Lista de alumnos
    lista_alumnos = ft.Dropdown(
        width=300,
        label="Alumnos",
        options=[
            ft.dropdown.Option("Juan Manuel Martínez"),
            ft.dropdown.Option("María Fernanda Pérez"),
            ft.dropdown.Option("José Luis González"),
            ft.dropdown.Option("Ana María Sánchez"),
            ft.dropdown.Option("Pedro Pérez Pérez"),
        ],
    )

    # Dropdowns de materias
    esp = ft.Dropdown(width=180, label="Español", options=[ft.dropdown.Option(str(i)) for i in range(10, 101, 10)])
    mat = ft.Dropdown(width=180, label="Matemáticas", options=[ft.dropdown.Option(str(i)) for i in range(10, 101, 10)])
    ing = ft.Dropdown(width=180, label="Inglés", options=[ft.dropdown.Option(str(i)) for i in range(10, 101, 10)])
    info = ft.Dropdown(width=180, label="Informática", options=[ft.dropdown.Option(str(i)) for i in range(10, 101, 10)])
    hist = ft.Dropdown(width=180, label="Historia", options=[ft.dropdown.Option(str(i)) for i in range(10, 101, 10)])
    geo = ft.Dropdown(width=180, label="Geografía", options=[ft.dropdown.Option(str(i)) for i in range(10, 101, 10)])
    hum = ft.Dropdown(width=180, label="Humanidades", options=[ft.dropdown.Option(str(i)) for i in range(10, 101, 10)])

    label_promedio = ft.Text(value="", size=20, color="white")

    # Tabla de calificaciones
    tabla_calificaciones = ft.DataTable(
        columns=[
            ft.DataColumn(label=ft.Text("Alumno")),
            ft.DataColumn(label=ft.Text("Español")),
            ft.DataColumn(label=ft.Text("Matemáticas")),
            ft.DataColumn(label=ft.Text("Inglés")),
            ft.DataColumn(label=ft.Text("Informática")),
            ft.DataColumn(label=ft.Text("Historia")),
            ft.DataColumn(label=ft.Text("Geografía")),
            ft.DataColumn(label=ft.Text("Humanidades")),
            ft.DataColumn(label=ft.Text("Promedio")),
            ft.DataColumn(label=ft.Text("Acción")),
        ],
        rows=[]
    )

    def reconstruir_inputs():
        # Crear nuevas instancias de los dropdowns para limpiar sus valores
        nonlocal lista_alumnos, esp, mat, ing, info, hist, geo, hum
        lista_alumnos.value = None
        esp.value = None
        mat.value = None
        ing.value = None
        info.value = None
        hist.value = None
        geo.value = None
        hum.value = None
        label_promedio.value = ""
        page.update()

    def limpiar_campos(e=None):
        reconstruir_inputs()
        if e:
            mostrar_snackbar("Campos limpiados.", ft.Colors.BLUE_500)

    def eliminar_fila(row_to_delete):
        try:
            tabla_calificaciones.rows.remove(row_to_delete)
            mostrar_snackbar("Alumno eliminado.", ft.Colors.GREEN_500)
            page.update()
        except Exception as ex:
            mostrar_snackbar(f"Error eliminando fila: {ex}", ft.Colors.RED_500)

    # Función para calcular promedio
    def calcular_promedio(e):
        if lista_alumnos.value in (None, ""):
            mostrar_snackbar("Selecciona un alumno.", ft.Colors.RED_500)
            return

        materias_values = {
            "Español": esp,
            "Matemáticas": mat,
            "Inglés": ing,
            "Informática": info,
            "Historia": hist,
            "Geografía": geo,
            "Humanidades": hum,
        }

        valores = []
        for nombre, d in materias_values.items():
            if d.value in (None, ""):
                mostrar_snackbar(f"Falta la calificación de {nombre}.", ft.Colors.RED_500)
                return
            valores.append(d.value)

        alumno = lista_alumnos.value
        for row in tabla_calificaciones.rows:
            if getattr(row.cells[0].content, "value", "") == alumno:
                mostrar_snackbar("Ese alumno ya tiene calificaciones registradas.", ft.Colors.ORANGE_500)
                return

        notas = [int(v) for v in valores]
        promedio = sum(notas) / len(notas)
        label_promedio.value = f"{promedio:.2f}"

        color_prom = (
            ft.Colors.GREEN_700 if promedio >= 90
            else ft.Colors.ORANGE_700 if promedio >= 70
            else ft.Colors.RED_700
        )

        boton_borrar = ft.IconButton(
            icon=ft.Icons.DELETE_OUTLINE,
            icon_color=ft.Colors.RED_600,
            tooltip="Eliminar alumno",
        )

        celdas = [ft.DataCell(ft.Text(alumno))]
        for v in valores:
            celdas.append(ft.DataCell(ft.Text(str(v))))
        celdas.append(ft.DataCell(ft.Text(f"{promedio:.2f}", color=color_prom, weight=ft.FontWeight.BOLD)))
        celdas.append(ft.DataCell(boton_borrar))

        nueva_fila = ft.DataRow(cells=celdas)
        tabla_calificaciones.rows.append(nueva_fila)

        boton_borrar.on_click = lambda ev, r=nueva_fila: eliminar_fila(r)

        mostrar_snackbar("Calificaciones agregadas.", ft.Colors.GREEN_500)
        limpiar_campos()
        page.update()

    def exportar_csv(e):
        if not tabla_calificaciones.rows:
            mostrar_snackbar("No hay datos para exportar.", ft.Colors.RED_500)
            return

        timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        ruta = Path.home() / "Downloads" / f"BOLETA_{timestamp}.csv"

        try:
            with open(ruta, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                # Excluimos la columna "Acción" del encabezado
                header = [getattr(c.label, "value", str(c.label)) for c in tabla_calificaciones.columns[:-1]]
                writer.writerow(header)
                for row in tabla_calificaciones.rows:
                    # Excluimos la celda de acción de los datos
                    fila = [
                        getattr(cell.content, "value", "") if isinstance(cell.content, ft.Text) else ""
                        for cell in row.cells[:-1]
                    ]
                    writer.writerow(fila)
            mostrar_snackbar(f"Exportado a {ruta}", ft.Colors.GREEN_500)
        except Exception as ex:
            mostrar_snackbar(f"Error exportando: {ex}", ft.Colors.RED_500)

    # Botón de acción
    boton_calcular = ft.ElevatedButton(
        text="Agregar Calificaciones",
        on_click=calcular_promedio,
        bgcolor="white",
        color="black",
    )

    boton_limpiar_campos = ft.IconButton(
        icon=ft.Icons.CLEAR_ALL_ROUNDED,
        tooltip="Limpiar campos",
        on_click=limpiar_campos,
        icon_color=ft.Colors.WHITE,
        icon_size=25,
    )

    boton_exportar = ft.ElevatedButton(
        "Exportar a CSV",
        icon=ft.Icons.DOWNLOAD_ROUNDED,
        on_click=exportar_csv,
        bgcolor=ft.Colors.GREEN_500,
        color=ft.Colors.WHITE,
        height=45,
    )

    # Acomodar los dropdowns de forma ordenada y adaptable
    fila_dropdowns = ft.ResponsiveRow(
        controls=[
            ft.Container(lista_alumnos, col={"xs": 12, "sm": 6, "md": 4, "lg": 3}),
            ft.Container(esp, col={"xs": 6, "sm": 4, "md": 2, "lg": 2}),
            ft.Container(mat, col={"xs": 6, "sm": 4, "md": 2, "lg": 2}),
            ft.Container(ing, col={"xs": 6, "sm": 4, "md": 2, "lg": 2}),
            ft.Container(info, col={"xs": 6, "sm": 4, "md": 2, "lg": 2}),
            ft.Container(hist, col={"xs": 6, "sm": 4, "md": 2, "lg": 2}),
            ft.Container(geo, col={"xs": 6, "sm": 4, "md": 2, "lg": 2}),
            ft.Container(hum, col={"xs": 6, "sm": 4, "md": 2, "lg": 2}),
        ],
        spacing=15,
        run_spacing=15,
        alignment=ft.MainAxisAlignment.CENTER,
    )

    fila_acciones = ft.Row(
        [boton_calcular, boton_limpiar_campos, boton_exportar, label_promedio],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=20,
    )

    # Agregar todo a la página
    page.add(
        ft.Column(
            [
                fila_dropdowns,
                fila_acciones,
                ft.Row([tabla_calificaciones], scroll=ft.ScrollMode.ADAPTIVE, expand=True), # Permitir scroll horizontal en la tabla
            ],
            spacing=25,
            alignment=ft.MainAxisAlignment.START, # Cambiado a START para mejor visualización
            expand=True,
        )
    )

ft.app(target=main, view=ft.WEB_BROWSER)