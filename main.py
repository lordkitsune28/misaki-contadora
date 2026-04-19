import flet as ft
import database as db
import os
import sys

def main(page: ft.Page):
    
    if hasattr(sys, '_MEIPASS'):
        ruta_base = os.path.join(sys._MEIPASS, "waifu")
    else:
        ruta_base = "waifu"

    page.window_icon = os.path.join(ruta_base, "icono_misaki.png")
    
    db.inicializar_db()
    
    # Configuraciones de la página
    page.window.title_bar_hidden = False
    page.window.icon = "icono_misaki.png"
    page.icon = "icono_misaki.png"
    page.title = "Misaki Contadora"
    page.bgcolor = "#F8F9FA" 
    page.window_width = 1100
    page.window_height = 850
    page.theme_mode = "light"
    page.padding = 40
    
    page.update() 

    # --- VARIABLES DE ESTADO ---
    lbl_saldo = ft.Text(f"${db.obtener_saldo():,.2f}", size=45, weight="bold", color="#2B2B2B")
    lista_historial = ft.ListView(
    expand=True, 
    spacing=10, 
    padding=20,
    height=400 # Dale un tamaño para que no flote sobre todo
)

    # --- LÓGICA DE ACTUALIZACIÓN ---
    def actualizar_ui():
        try:
            # 1. Traer datos frescos
            historial = db.obtener_historial()
            saldo = db.obtener_saldo()
            
            # 2. Actualizamos el saldo en pantalla ANTES del update
            lbl_saldo.value = f"${saldo:,.2f}"
            
            # 3. Limpieza y llenado de la lista
            lista_historial.controls.clear()
            
            if not historial:
                lista_historial.controls.append(ft.Text("No hay movimientos aún", color="grey"))
            
            for tipo, nom, mon, fecha in historial:
                es_gasto = tipo == "gasto"
                fila = ft.Row([
                    ft.Container(width=10, height=10, bgcolor="red" if es_gasto else "green", border_radius=2),
                    ft.Text(nom, weight="bold", size=14, color="black", expand=True),
                    ft.Text(f"${mon:,.2f}", size=14, color="red" if es_gasto else "green")
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
                
                lista_historial.controls.append(fila)
            
            # 4. Refresco doble para asegurar la tostadora
            lista_historial.update() 
            page.update() # <--- Esto refresca el lbl_saldo también
            
        except Exception as e:
            print(f"ERROR CRÍTICO EN UI: {e}")

    def registrar_gasto(e):
        if txt_nombre.value and txt_monto.value:
            try:
                db.agregar_transaccion("gasto", txt_nombre.value, float(txt_monto.value))
                txt_nombre.value = ""
                txt_monto.value = ""
                actualizar_ui()
            except ValueError:
                pass

    def registrar_ingreso(e):
        # 1. El campo de texto (Autofocus para que escribas de una)
        txt_ing = ft.TextField(
            label="Monto a ingresar", 
            keyboard_type="number", 
            prefix=ft.Text("$ "), 
            autofocus=True,
            border_color="#3f51b5"
        )

        # 2. La función que limpia y cierra
        def cerrar_todo(ev):
            page.overlay.clear()
            page.update()
            actualizar_ui() # Para que el saldo nuevo aparezca atrás

        # 3. La función que guarda
        def confirmar(ev):
            if txt_ing.value:
                try:
                    db.agregar_transaccion("ingreso", "Depósito", float(txt_ing.value))
                    cerrar_todo(ev)
                except Exception as ex:
                    print(f"Error en DB: {ex}")

        cuadro_diseno = ft.Container(
            content=ft.Column([
                ft.Text("Ingresar Dinero", size=22, weight="bold", color="#1a237e"),
                txt_ing,
                ft.Row([
                    ft.TextButton("Cancelar", on_click=cerrar_todo),
                    ft.FilledButton("Confirmar", on_click=confirmar, bgcolor="#3f51b5"),
                ], alignment="end")
            ], tight=True),
            bgcolor="white",
            padding=25,
            border_radius=20,
            width=350,
            shadow=ft.BoxShadow(blur_radius=20, color="#33000000"),
            # <-- AQUÍ NO PONGAS MARGEN, QUÍTALO.
        )

        # 4. AQUÍ VA LO QUE TE DIJE (La capa que centra)
        # Ponlo justo antes del page.overlay.append
        capa_final = ft.Container(
            content=cuadro_diseno, # Metemos el diseño adentro
            alignment=ft.alignment.Alignment(0, 0), # <--- EL CENTRO SIN ERRORES
            expand=True, 
            bgcolor="#44000000",
        )

        # 5. EL FINAL (Esto es lo más importante)
        page.overlay.append(capa_final) # <--- AGREGAMOS LA CAPA FINAL, NO EL CUADRO
        page.update()

    # --- COLUMNA IZQUIERDA (Gatos e Historial) ---
    txt_nombre = ft.TextField(label="¿En qué gastaste?", expand=True, border_radius=15, bgcolor="white")
    txt_monto = ft.TextField(
        label="Monto", 
        width=150, 
        keyboard_type="number", 
        border_radius=15,
        prefix=ft.Text("$") 
    )
    
    # Botón con tu imagen de diskette
    btn_add = ft.Container(
        content=ft.Image(src="waifu/btn_add.png", width=25, height=25),
        on_click=registrar_gasto,
        padding=ft.Padding.only(left=10)
    )

    # --- PANEL DERECHO (Saldo, Ingresos y Misaki) ---
    panel_derecho = ft.Column(
        width=350, spacing=25,
        controls=[
            # Tarjeta de Saldo e Ingreso
            ft.Container(
                padding=30, bgcolor="white", border_radius=25,
                shadow=ft.BoxShadow(blur_radius=20, color="#10000000"),
                content=ft.Column([
                    ft.Text("Saldo Disponible", size=18, color="grey700"),
                    lbl_saldo,
                    ft.Divider(height=10, color="transparent"),
                    # CORRECCIÓN: Texto posicional sin 'text='
                    ft.FilledButton(
                        "Ingreso de Dinero",
                        icon="add",
                        on_click=registrar_ingreso,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=15)),
                        height=50, width=250
                    )
                ], horizontal_alignment="center")
            ),
            # Waifu y Diálogo
            ft.Stack([
                ft.Image(src="waifu/misaki.png", width=320, border_radius=25),
                ft.Container(
                    content=ft.Text(
                        "¡Hola!\n¿Hoy ahorramos?", 
                        size=13, weight="bold", color="black", text_align="center"
                    ),
                    bottom=160, right=50, width=120, height=50,
                    alignment=ft.Alignment(-23, -2)
                )
            ])
        ]
    )

    # --- LAYOUT PRINCIPAL ---
    page.add(
        ft.Row(
            expand=True, spacing=50,
            controls=[
                ft.Column([
                    ft.Text("Misaki Contadora", size=40, weight="bold", color="#1A237E"),
                    ft.Row([txt_nombre, txt_monto, btn_add], spacing=15),
                    ft.Divider(height=30),
                    ft.Text("Historial de Gastos", size=22, weight="bold"),
                    lista_historial
                ], expand=True),
                panel_derecho
            ]
        )
    )
    actualizar_ui()

if __name__ == "__main__":
    ft.run(main, assets_dir="waifu")