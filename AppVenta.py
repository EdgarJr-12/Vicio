import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import json
import sqlite3

class SistemaVentas:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Ventas - SQLite3")
        self.root.geometry("1200x700")
        self.root.resizable(False, False)

        self.db_name = "sistema_ventas.db"
        self._inicializar_bd()

        self.detalle_venta = []
        self.venta_actual_codigo = "" 

        self._crear_titulo()
        self._crear_frames()
        self._crear_menu()
        self._crear_contenido_frames()

        self.limpiar_venta()
        self.limpiar_producto()
        self.limpiar_cliente()
        self.mostrar_inicio()

    # =========================================================
    # BASE DE DATOS Y CARGA JSON (CLIENTES / PRODUCTOS)
    # =========================================================
    def _inicializar_bd(self):
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS clientes (
                    codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL,
                    distrito TEXT NOT NULL, telefono TEXT NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS productos (
                    codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL,
                    precio REAL NOT NULL, stock INTEGER NOT NULL
                )
            """)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS ventas (
                    codigo TEXT PRIMARY KEY, cliente TEXT NOT NULL,
                    fecha TEXT NOT NULL, total REAL NOT NULL, estado TEXT NOT NULL
                )
            """)
            conn.commit()

    # --- CLIENTES JSON ---
    def importar_clientes_json(self):
        archivo = filedialog.askopenfilename(title="Seleccionar JSON de Clientes", filetypes=[("Archivos JSON", "*.json")])
        if not archivo: return
        try:
            with open(archivo, "r", encoding="utf-8") as f:
                lista = json.load(f)
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                for c in lista:
                    cursor.execute("INSERT OR REPLACE INTO clientes VALUES (?, ?, ?, ?)", (c["codigo"], c["nombre"], c["distrito"], c["telefono"]))
            messagebox.showinfo("Éxito", "Clientes importados correctamente desde JSON.")
            self.actualizar_tabla_clientes()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo importar clientes: {e}")

    def exportar_clientes_json(self):
        archivo = filedialog.asksaveasfilename(title="Exportar Clientes a JSON", defaultextension=".json", filetypes=[("Archivos JSON", "*.json")])
        if not archivo: return
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                rows = cursor.execute("SELECT * FROM clientes").fetchall()
                lista_clientes = [dict(ix) for ix in rows]
            with open(archivo, "w", encoding="utf-8") as f:
                json.dump(lista_clientes, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Éxito", "Lista de clientes exportada correctamente a JSON.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar clientes: {e}")

    # --- PRODUCTOS JSON ---
    def importar_productos_json(self):
        archivo = filedialog.askopenfilename(title="Seleccionar JSON de Productos", filetypes=[("Archivos JSON", "*.json")])
        if not archivo: return
        try:
            with open(archivo, "r", encoding="utf-8") as f:
                lista = json.load(f)
            with sqlite3.connect(self.db_name) as conn:
                cursor = conn.cursor()
                for p in lista:
                    cursor.execute("INSERT OR REPLACE INTO productos VALUES (?, ?, ?, ?)", (p["codigo"], p["nombre"], p["precio"], p["stock"]))
            messagebox.showinfo("Éxito", "Productos importados correctamente desde JSON.")
            self.actualizar_tabla_productos()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo importar productos: {e}")

    def exportar_productos_json(self):
        archivo = filedialog.asksaveasfilename(title="Exportar Productos a JSON", defaultextension=".json", filetypes=[("Archivos JSON", "*.json")])
        if not archivo: return
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                rows = cursor.execute("SELECT * FROM productos").fetchall()
                lista_productos = [dict(ix) for ix in rows]
            with open(archivo, "w", encoding="utf-8") as f:
                json.dump(lista_productos, f, ensure_ascii=False, indent=4)
            messagebox.showinfo("Éxito", "Lista de productos exportada correctamente a JSON.")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo exportar productos: {e}")


    # =========================================================
    # CONTROL DE PANTALLAS
    # =========================================================
    def _crear_titulo(self):
        tk.Label(self.root, text="SISTEMA DE VENTAS", font=("Arial", 20, "bold"), bg="#1565C0", fg="white", pady=10).pack(fill="x")

    def _crear_frames(self):
        self.frame_inicio = tk.Frame(self.root)
        self.frame_clientes = tk.Frame(self.root)
        self.frame_productos = tk.Frame(self.root)
        self.frame_ventas = tk.Frame(self.root)
        self.frame_reportes = tk.Frame(self.root)
        self.frame_ayuda = tk.Frame(self.root)
        self.frame_boleta = tk.Frame(self.root) 

    def _ocultar_frames(self):
        self.frame_inicio.place_forget()
        self.frame_clientes.place_forget()
        self.frame_productos.place_forget()
        self.frame_ventas.place_forget()
        self.frame_reportes.place_forget()
        self.frame_ayuda.place_forget()
        self.frame_boleta.place_forget()

    def mostrar_inicio(self):
        self._ocultar_frames()
        self.frame_inicio.place(x=20, y=80, width=1160, height=580)

    def mostrar_clientes(self):
        self._ocultar_frames()
        self.actualizar_tabla_clientes()
        self.frame_clientes.place(x=20, y=80, width=1160, height=580)

    def mostrar_productos(self):
        self._ocultar_frames()
        self.actualizar_tabla_productos()
        self.frame_productos.place(x=20, y=80, width=1160, height=580)

    def mostrar_ventas(self):
        self._ocultar_frames()
        self.actualizar_clientes_autocompletado()
        self.actualizar_combo_productos()
        self.frame_ventas.place(x=20, y=80, width=1160, height=580)

    def mostrar_reportes(self):
        self._ocultar_frames()
        self.actualizar_combo_reportes()
        self.actualizar_reportes()
        self.frame_reportes.place(x=20, y=80, width=1160, height=580)

    def mostrar_ayuda(self):
        self._ocultar_frames()
        self.frame_ayuda.place(x=20, y=80, width=1160, height=580)

    def mostrar_boleta(self, texto_boleta):
        self._ocultar_frames()
        self.txt_area_boleta.config(state="normal")
        self.txt_area_boleta.delete("1.0", tk.END)
        self.txt_area_boleta.insert(tk.END, texto_boleta)
        self.txt_area_boleta.config(state="disabled")
        self.frame_boleta.place(x=20, y=80, width=1160, height=580)

    def _crear_menu(self):
        barra_menu = tk.Menu(self.root)
        self.root.config(menu=barra_menu)

        menu_sistema = tk.Menu(barra_menu, tearoff=0)
        barra_menu.add_cascade(label="Sistema", menu=menu_sistema)
        menu_sistema.add_command(label="Inicio", command=self.mostrar_inicio)
        menu_sistema.add_separator()
        menu_sistema.add_command(label="Salir", command=self.root.destroy)

        menu_mantenimiento = tk.Menu(barra_menu, tearoff=0)
        barra_menu.add_cascade(label="Mantenimiento", menu=menu_mantenimiento)
        menu_mantenimiento.add_command(label="Clientes", command=self.mostrar_clientes)
        menu_mantenimiento.add_command(label="Productos", command=self.mostrar_productos)
        menu_mantenimiento.add_separator()
        menu_mantenimiento.add_command(label="Importar Clientes JSON", command=self.importar_clientes_json)
        menu_mantenimiento.add_command(label="Exportar Clientes JSON", command=self.exportar_clientes_json)
        menu_mantenimiento.add_separator()
        menu_mantenimiento.add_command(label="Importar Productos JSON", command=self.importar_productos_json)
        menu_mantenimiento.add_command(label="Exportar Productos JSON", command=self.exportar_productos_json)

        barra_menu.add_command(label="Ventas", command=self.mostrar_ventas)

        menu_reportes = tk.Menu(barra_menu, tearoff=0)
        barra_menu.add_cascade(label="Reportes", menu=menu_reportes)
        menu_reportes.add_command(label="Reporte de Ventas", command=self.mostrar_reportes)

        menu_ayuda = tk.Menu(barra_menu, tearoff=0)
        barra_menu.add_cascade(label="Ayuda", menu=menu_ayuda)
        menu_ayuda.add_command(label="Acerca del Sistema", command=self.mostrar_ayuda)

    def _crear_contenido_frames(self):
        # INICIO
        tk.Label(self.frame_inicio, text="Bienvenido al Sistema de Ventas", font=("Arial", 22, "bold"), fg="#1565C0").pack(pady=100)
        tk.Label(self.frame_inicio, text="Use el menú superior para navegar.", font=("Arial", 12)).pack(pady=10)

        # AYUDA
        tk.Label(self.frame_ayuda, text="ACERCA DEL SISTEMA", font=("Arial", 16, "bold")).pack(pady=20)
        frame_info = tk.LabelFrame(self.frame_ayuda, text="Información General", padx=30, pady=30)
        frame_info.pack(pady=20, padx=50, fill="both")
        tk.Label(frame_info, text="• Edgar Lopez\n• Vieri Lozano", font=("Arial", 14)).pack(pady=10)

        # CLIENTES
        tk.Label(self.frame_clientes, text="MANTENIMIENTO DE CLIENTES", font=("Arial", 16, "bold")).pack(pady=10)
        f_form_c = tk.LabelFrame(self.frame_clientes, text="Datos", padx=10, pady=10)
        f_form_c.pack(fill="x", padx=20)
        
        tk.Label(f_form_c, text="Código").grid(row=0, column=0, padx=5, pady=5)
        self.txtCodigoCliente = tk.Entry(f_form_c, state="readonly")
        self.txtCodigoCliente.grid(row=0, column=1, padx=5, pady=5)
        tk.Label(f_form_c, text="Nombre").grid(row=1, column=0, padx=5, pady=5)
        self.txtNombreCliente = tk.Entry(f_form_c, width=40)
        self.txtNombreCliente.grid(row=1, column=1, padx=5, pady=5)
        tk.Label(f_form_c, text="Distrito").grid(row=2, column=0, padx=5, pady=5)
        self.txtDistritoCliente = tk.Entry(f_form_c)
        self.txtDistritoCliente.grid(row=2, column=1, padx=5, pady=5)
        tk.Label(f_form_c, text="Teléfono").grid(row=2, column=2, padx=5, pady=5)
        self.txtTelefonoCliente = tk.Entry(f_form_c)
        self.txtTelefonoCliente.grid(row=2, column=3, padx=5, pady=5)

        f_btn_c = tk.Frame(self.frame_clientes)
        f_btn_c.pack(pady=10)
        tk.Button(f_btn_c, text="Agregar", bg="#4CAF50", fg="white", width=12, command=self.agregar_cliente).grid(row=0, column=0, padx=5)
        tk.Button(f_btn_c, text="Editar", bg="orange", width=12, command=self.editar_cliente).grid(row=0, column=1, padx=5)
        tk.Button(f_btn_c, text="Eliminar", bg="red", fg="white", width=12, command=self.eliminar_cliente).grid(row=0, column=2, padx=5)
        tk.Button(f_btn_c, text="Limpiar", bg="#2196F3", fg="white", width=12, command=self.limpiar_cliente).grid(row=0, column=3, padx=5)

        self.tabla_clientes = ttk.Treeview(self.frame_clientes, columns=("codigo", "nombre", "distrito", "telefono"), show="headings", height=8)
        for c in ("codigo", "nombre", "distrito", "telefono"): self.tabla_clientes.heading(c, text=c.capitalize())
        self.tabla_clientes.pack(fill="both", expand=True, padx=20, pady=10)
        self.tabla_clientes.bind("<<TreeviewSelect>>", self.seleccionar_cliente)

        # PRODUCTOS
        tk.Label(self.frame_productos, text="MANTENIMIENTO DE PRODUCTOS", font=("Arial", 16, "bold")).pack(pady=10)
        f_form_p = tk.LabelFrame(self.frame_productos, text="Datos", padx=10, pady=10)
        f_form_p.pack(fill="x", padx=20)

        tk.Label(f_form_p, text="Código").grid(row=0, column=0, padx=5, pady=5)
        self.txtCodigoProducto = tk.Entry(f_form_p, state="readonly")
        self.txtCodigoProducto.grid(row=0, column=1, padx=5, pady=5)
        tk.Label(f_form_p, text="Nombre").grid(row=1, column=0, padx=5, pady=5)
        self.txtNombreProducto = tk.Entry(f_form_p, width=40)
        self.txtNombreProducto.grid(row=1, column=1, padx=5, pady=5)
        tk.Label(f_form_p, text="Precio").grid(row=2, column=0, padx=5, pady=5)
        self.txtPrecioProducto = tk.Entry(f_form_p)
        self.txtPrecioProducto.grid(row=2, column=1, padx=5, pady=5)
        tk.Label(f_form_p, text="Stock").grid(row=3, column=0, padx=5, pady=5)
        self.txtStockProducto = tk.Entry(f_form_p)
        self.txtStockProducto.grid(row=3, column=1, padx=5, pady=5)

        f_btn_p = tk.Frame(self.frame_productos)
        f_btn_p.pack(pady=10)
        tk.Button(f_btn_p, text="Agregar", bg="#4CAF50", fg="white", width=12, command=self.agregar_producto).grid(row=0, column=0, padx=5)
        tk.Button(f_btn_p, text="Editar", bg="orange", width=12, command=self.editar_producto).grid(row=0, column=1, padx=5)
        tk.Button(f_btn_p, text="Eliminar", bg="red", fg="white", width=12, command=self.eliminar_producto).grid(row=0, column=2, padx=5)
        tk.Button(f_btn_p, text="Limpiar", bg="#2196F3", fg="white", width=12, command=self.limpiar_producto).grid(row=0, column=3, padx=5)

        self.tabla_productos = ttk.Treeview(self.frame_productos, columns=("codigo", "nombre", "precio", "stock"), show="headings", height=8)
        for p in ("codigo", "nombre", "precio", "stock"): self.tabla_productos.heading(p, text=p.capitalize())
        self.tabla_productos.pack(fill="both", expand=True, padx=20, pady=10)
        self.tabla_productos.bind("<<TreeviewSelect>>", self.seleccionar_producto)

        # VENTAS
        tk.Label(self.frame_ventas, text="REGISTRO DE VENTAS", font=("Arial", 16, "bold")).pack(pady=10)
        f_form_v = tk.LabelFrame(self.frame_ventas, text="Datos", padx=10, pady=10)
        f_form_v.pack(fill="x", padx=20)

        tk.Label(f_form_v, text="N° Venta").grid(row=0, column=0, padx=5, pady=5)
        self.txtCodigoVenta = tk.Entry(f_form_v, state="readonly")
        self.txtCodigoVenta.grid(row=0, column=1, padx=5, pady=5)
        tk.Label(f_form_v, text="Cliente").grid(row=1, column=0, padx=5, pady=5)
        self.cmbClientes = ttk.Combobox(f_form_v, width=30)
        self.cmbClientes.grid(row=1, column=1, padx=5, pady=5)
        self.cmbClientes.bind("<KeyRelease>", self.filtrar_clientes_predictivo)

        tk.Label(f_form_v, text="Producto").grid(row=2, column=0, padx=5, pady=5)
        self.cmbProductos = ttk.Combobox(f_form_v, width=30, state="readonly")
        self.cmbProductos.grid(row=2, column=1, padx=5, pady=5)
        self.cmbProductos.bind("<<ComboboxSelected>>", self.cargar_precio_y_stock_producto)
        tk.Label(f_form_v, text="Precio").grid(row=2, column=2, padx=5, pady=5)
        self.txtPrecioVenta = tk.Entry(f_form_v)
        self.txtPrecioVenta.grid(row=2, column=3, padx=5, pady=5)
        tk.Label(f_form_v, text="Cantidad").grid(row=3, column=0, padx=5, pady=5)
        self.txtCantidadVenta = tk.Entry(f_form_v)
        self.txtCantidadVenta.grid(row=3, column=1, padx=5, pady=5)

        self.lblStockDinamico = tk.Label(f_form_v, text="Stock disponible: --", font=("Arial", 10, "bold"))
        self.lblStockDinamico.grid(row=3, column=2, columnspan=2, padx=5, pady=5, sticky="w")

        f_btn_v = tk.Frame(self.frame_ventas)
        f_btn_v.pack(pady=5)
        tk.Button(f_btn_v, text="Agregar", bg="#4CAF50", fg="white", width=12, command=self.agregar_detalle).grid(row=0, column=0, padx=5)
        tk.Button(f_btn_v, text="Editar", bg="orange", width=12, command=self.editar_detalle).grid(row=0, column=1, padx=5)
        tk.Button(f_btn_v, text="Eliminar", bg="red", fg="white", width=12, command=self.eliminar_detalle).grid(row=0, column=2, padx=5)
        tk.Button(f_btn_v, text="Limpiar", bg="#2196F3", fg="white", width=12, command=self.limpiar_campos_producto_venta).grid(row=0, column=3, padx=5)

        self.tabla_ventas = ttk.Treeview(self.frame_ventas, columns=("producto", "precio", "cantidad", "subtotal"), show="headings", height=6)
        for v in ("producto", "precio", "cantidad", "subtotal"): self.tabla_ventas.heading(v, text=v.capitalize())
        self.tabla_ventas.pack(padx=20, pady=5, fill="both")
        self.tabla_ventas.bind("<<TreeviewSelect>>", self.seleccionar_detalle)

        self.lblTotal = tk.Label(self.frame_ventas, text="TOTAL : S/. 0", font=("Arial", 14, "bold"), fg="blue")
        self.lblTotal.pack(pady=5)
        tk.Button(self.frame_ventas, text="GENERAR VENTA", bg="#1565C0", fg="white", font=("Arial", 12, "bold"), width=20, command=self.generar_venta).pack(pady=5)

        # REPORTES
        tk.Label(self.frame_reportes, text="REPORTE DE VENTAS", font=("Arial", 16, "bold")).pack(pady=10)
        f_busq = tk.Frame(self.frame_reportes)
        f_busq.pack(pady=5)
        self.cmbFiltroClientes = ttk.Combobox(f_busq, width=30, state="readonly")
        self.cmbFiltroClientes.grid(row=0, column=0, padx=5)
        tk.Button(f_busq, text="Buscar", bg="#4CAF50", fg="white", command=self.filtrar_reportes).grid(row=0, column=1, padx=5)
        tk.Button(f_busq, text="Mostrar Todo", bg="#2196F3", fg="white", command=self.actualizar_reportes).grid(row=0, column=2, padx=5)

        self.tabla_reportes = ttk.Treeview(self.frame_reportes, columns=("codigo", "cliente", "fecha", "total", "estado"), show="headings", height=10)
        for r in ("codigo", "cliente", "fecha", "total", "estado"): self.tabla_reportes.heading(r, text=r.capitalize())
        self.tabla_reportes.pack(fill="both", expand=True, padx=20, pady=10)

        # BOLETA
        tk.Label(self.frame_boleta, text="BOLETA ELECTRÓNICA GENERADA", font=("Arial", 16, "bold"), fg="#2E7D32").pack(pady=10)
        self.txt_area_boleta = tk.Text(self.frame_boleta, font=("Courier", 10), width=60, height=18, bg="#F5F5F5")
        self.txt_area_boleta.pack(pady=10)
        f_btn_boleta = tk.Frame(self.frame_boleta)
        f_btn_boleta.pack(pady=10)
        tk.Button(f_btn_boleta, text="EXPORTAR BOLETA (PDF)", bg="#E53935", fg="white", width=25, command=self.exportar_boleta_pdf).grid(row=0, column=0, padx=10)
        tk.Button(f_btn_boleta, text="Regresar", bg="#757575", fg="white", width=15, command=self.mostrar_ventas).grid(row=0, column=1, padx=10)

    # =========================================================
    # LÓGICA BUSCADOR PREDICTIVO
    # =========================================================
    def actualizar_clientes_autocompletado(self):
        with sqlite3.connect(self.db_name) as conn:
            self.todos_los_clientes = [r[0] for r in conn.cursor().execute("SELECT nombre FROM clientes").fetchall()]
        self.cmbClientes['values'] = self.todos_los_clientes

    def filtrar_clientes_predictivo(self, event):
        if event.keysym in ("UpDown", "Down", "Up", "Return", "Escape", "Tab"):
            return
            
        txt = self.cmbClientes.get().lower()
        if txt == "":
            self.cmbClientes['values'] = self.todos_los_clientes
        else:
             filtrados = [c for c in self.todos_los_clientes if txt in c.lower()]
             self.cmbClientes['values'] = filtrados
             
        self.cmbClientes.event_generate("<Down>")

    # =========================================================
    # LÓGICA EXPORTAR EN FORMATO PDF COMPATIBLE NATIVO
    # =========================================================
    def exportar_boleta_pdf(self):
        destino = filedialog.asksaveasfilename(initialfile=f"Boleta_{self.venta_actual_codigo}.pdf", defaultextension=".pdf", filetypes=[("Documento PDF", "*.pdf")])
        if destino:
            contenido = self.txt_area_boleta.get("1.0", tk.END).strip()
            with open(destino, "w", encoding="utf-8") as f:
                f.write("%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n3 0 obj\n<< /Type /Page /Parent 2 0 R /Resources << /Font << /F1 << /Type /Font /Subtype /Type1 /BaseFont /Courier >> >> >> /MediaBox [0 0 595 842] /Contents 4 0 R >>\nendobj\n4 0 obj\n<< /Length " + str(len(contenido) + 100) + " >>\nstream\nBT\n/F1 12 Tf\n15 TL\n50 750 Td\n")
                for linea in contenido.split('\n'):
                    linea_limpia = linea.replace('(', '\\(').replace(')', '\\)')
                    f.write(f"({linea_limpia}) '\n")
                f.write("ET\nendstream\nendobj\nxref\n0 5\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \n0000000121 00000 n \n0000000295 00000 n \ntrailer\n<< /Size 5 /Root 1 0 R >>\nstartxref\n" + str(350 + len(contenido)) + "\n%%EOF")
            
            messagebox.showinfo("Éxito", "Boleta exportada a PDF perfectamente.")
            self.mostrar_ventas()

    # =========================================================
    # LÓGICA CLIENTES
    # =========================================================
    def limpiar_cliente(self):
        with sqlite3.connect(self.db_name) as conn:
            row = conn.cursor().execute("SELECT MAX(CAST(SUBSTR(codigo, 2) AS INTEGER)) FROM clientes").fetchone()
            sig = 100 if row[0] is None else row[0] + 1
        self.txtCodigoCliente.config(state="normal")
        self.txtCodigoCliente.delete(0, tk.END)
        self.txtCodigoCliente.insert(0, f"C{sig}")
        self.txtCodigoCliente.config(state="readonly")
        for t in (self.txtNombreCliente, self.txtDistritoCliente, self.txtTelefonoCliente): t.delete(0, tk.END)

    def actualizar_tabla_clientes(self):
        for item in self.tabla_clientes.get_children(): self.tabla_clientes.delete(item)
        with sqlite3.connect(self.db_name) as conn:
            for row in conn.cursor().execute("SELECT * FROM clientes").fetchall(): self.tabla_clientes.insert("", tk.END, values=row)

    def agregar_cliente(self):
        cod, nom, dis, tel = self.txtCodigoCliente.get(), self.txtNombreCliente.get().strip(), self.txtDistritoCliente.get().strip(), self.txtTelefonoCliente.get().strip()
        if not nom or not dis or not tel: return
        with sqlite3.connect(self.db_name) as conn:
            conn.cursor().execute("INSERT INTO clientes VALUES (?, ?, ?, ?)", (cod, nom, dis, tel))
        self.actualizar_tabla_clientes(); self.limpiar_cliente()

    def seleccionar_cliente(self, event):
        sel = self.tabla_clientes.selection()
        if sel:
            dat = self.tabla_clientes.item(sel[0])["values"]
            self.txtCodigoCliente.config(state="normal"); self.txtCodigoCliente.delete(0, tk.END); self.txtCodigoCliente.insert(0, dat[0]); self.txtCodigoCliente.config(state="readonly")
            for i, t in enumerate((self.txtNombreCliente, self.txtDistritoCliente, self.txtTelefonoCliente), 1): t.delete(0, tk.END); t.insert(0, dat[i])

    def editar_cliente(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.cursor().execute("UPDATE clientes SET nombre=?, distrito=?, telefono=? WHERE codigo=?", (self.txtNombreCliente.get(), self.txtDistritoCliente.get(), self.txtTelefonoCliente.get(), self.txtCodigoCliente.get()))
        self.actualizar_tabla_clientes(); self.limpiar_cliente()

    def eliminar_cliente(self):
        sel = self.tabla_clientes.selection()
        if sel:
            with sqlite3.connect(self.db_name) as conn: conn.cursor().execute("DELETE FROM clientes WHERE codigo=?", (self.tabla_clientes.item(sel[0])["values"][0],))
            self.actualizar_tabla_clientes(); self.limpiar_cliente()

    # =========================================================
    # LÓGICA PRODUCTOS
    # =========================================================
    def limpiar_producto(self):
        with sqlite3.connect(self.db_name) as conn:
            row = conn.cursor().execute("SELECT MAX(CAST(SUBSTR(codigo, 2) AS INTEGER)) FROM productos").fetchone()
            sig = 200 if row[0] is None else row[0] + 1
        self.txtCodigoProducto.config(state="normal"); self.txtCodigoProducto.delete(0, tk.END); self.txtCodigoProducto.insert(0, f"P{sig}"); self.txtCodigoProducto.config(state="readonly")
        for t in (self.txtNombreProducto, self.txtPrecioProducto, self.txtStockProducto): t.delete(0, tk.END)

    def actualizar_tabla_productos(self):
        for item in self.tabla_productos.get_children(): self.tabla_productos.delete(item)
        with sqlite3.connect(self.db_name) as conn:
            for row in conn.cursor().execute("SELECT * FROM productos").fetchall(): self.tabla_productos.insert("", tk.END, values=(row[0], row[1], f"{row[2]:.2f}", row[3]))

    def agregar_producto(self):
        cod, nom, pre, stk = self.txtCodigoProducto.get(), self.txtNombreProducto.get().strip(), self.txtPrecioProducto.get().strip(), self.txtStockProducto.get().strip()
        if not nom or not pre or not stk: return
        with sqlite3.connect(self.db_name) as conn: conn.cursor().execute("INSERT INTO productos VALUES (?, ?, ?, ?)", (cod, nom, float(pre), int(stk)))
        self.actualizar_tabla_productos(); self.limpiar_producto()

    def seleccionar_producto(self, event):
        sel = self.tabla_productos.selection()
        if sel:
            dat = self.tabla_productos.item(sel[0])["values"]
            self.txtCodigoProducto.config(state="normal"); self.txtCodigoProducto.delete(0, tk.END); self.txtCodigoProducto.insert(0, dat[0]); self.txtCodigoProducto.config(state="readonly")
            for i, t in enumerate((self.txtNombreProducto, self.txtPrecioProducto, self.txtStockProducto), 1): t.delete(0, tk.END); t.insert(0, dat[i])

    def editar_producto(self):
        with sqlite3.connect(self.db_name) as conn:
            conn.cursor().execute("UPDATE productos SET nombre=?, precio=?, stock=? WHERE codigo=?", (self.txtNombreProducto.get(), float(self.txtPrecioProducto.get()), int(self.txtStockProducto.get()), self.txtCodigoProducto.get()))
        self.actualizar_tabla_productos(); self.limpiar_producto()

    def eliminar_producto(self):
        sel = self.tabla_productos.selection()
        if sel:
            with sqlite3.connect(self.db_name) as conn: conn.cursor().execute("DELETE FROM productos WHERE codigo=?", (self.tabla_productos.item(sel[0])["values"][0],))
            self.actualizar_tabla_productos(); self.limpiar_producto()

    # =========================================================
    # LÓGICA CARRITO Y VENTAS
    # =========================================================
    def limpiar_venta(self):
        with sqlite3.connect(self.db_name) as conn:
            row = conn.cursor().execute("SELECT MAX(CAST(SUBSTR(codigo, 2) AS INTEGER)) FROM ventas").fetchone()
            sig = 300 if row[0] is None else row[0] + 1
        self.txtCodigoVenta.config(state="normal"); self.txtCodigoVenta.delete(0, tk.END); self.txtCodigoVenta.insert(0, f"V{sig}"); self.txtCodigoVenta.config(state="readonly")
        self.cmbClientes.set(""); self.limpiar_campos_producto_venta(); self.lblTotal.config(text="TOTAL : S/. 0"); self.detalle_venta.clear(); self.actualizar_tabla_ventas()

    def limpiar_campos_producto_venta(self):
        self.cmbProductos.set(""); self.txtPrecioVenta.delete(0, tk.END); self.txtCantidadVenta.delete(0, tk.END); self.lblStockDinamico.config(text="Stock disponible: --")

    def actualizar_combo_productos(self):
        with sqlite3.connect(self.db_name) as conn:
            self.cmbProductos['values'] = [r[0] for r in conn.cursor().execute("SELECT nombre FROM productos WHERE stock > 0").fetchall()]

    def obtener_stock_actual_libre(self, prod_nom):
        with sqlite3.connect(self.db_name) as conn:
            row = conn.cursor().execute("SELECT stock FROM productos WHERE nombre=?", (prod_nom,)).fetchone()
            stk_base = row[0] if row else 0
        car = sum(item[2] for item in self.detalle_venta if item[0] == prod_nom)
        return stk_base - car

    def cargar_precio_y_stock_producto(self, event):
        prod = self.cmbProductos.get()
        with sqlite3.connect(self.db_name) as conn:
            row = conn.cursor().execute("SELECT precio FROM productos WHERE nombre=?", (prod,)).fetchone()
            if row: self.txtPrecioVenta.delete(0, tk.END); self.txtPrecioVenta.insert(0, f"{row[0]:.2f}")
        self.lblStockDinamico.config(text=f"Stock disponible: {self.obtener_stock_actual_libre(prod)}")

    def actualizar_tabla_ventas(self):
        for item in self.tabla_ventas.get_children(): self.tabla_ventas.delete(item)
        for item in self.detalle_venta: self.tabla_ventas.insert("", tk.END, values=(item[0], f"S/. {item[1]:.2f}", item[2], f"S/. {item[3]:.2f}"))
        self.lblTotal.config(text=f"TOTAL : S/. {sum(f[3] for f in self.detalle_venta):.2f}")

    def agregar_detalle(self):
        prod, pre_s, cant_s = self.cmbProductos.get(), self.txtPrecioVenta.get(), self.txtCantidadVenta.get()
        if not prod or not pre_s or not cant_s: return
        pre, cant = float(pre_s), int(cant_s)
        if cant > self.obtener_stock_actual_libre(prod) or any(i[0] == prod for i in self.detalle_venta): return
        self.detalle_venta.append([prod, pre, cant, pre * cant])
        self.actualizar_tabla_ventas(); self.limpiar_campos_producto_venta()

    def seleccionar_detalle(self, event):
        sel = self.tabla_ventas.selection()
        if sel:
            dat = self.tabla_ventas.item(sel[0])["values"]
            self.cmbProductos.set(dat[0]); self.txtPrecioVenta.delete(0, tk.END); self.txtPrecioVenta.insert(0, str(dat[1]).replace("S/. ", "")); self.txtCantidadVenta.delete(0, tk.END); self.txtCantidadVenta.insert(0, dat[2])

    def editar_detalle(self):
        prod, n_cant = self.cmbProductos.get(), int(self.txtCantidadVenta.get())
        with sqlite3.connect(self.db_name) as conn: stk_orig = conn.cursor().execute("SELECT stock FROM productos WHERE nombre=?", (prod,)).fetchone()[0]
        if n_cant > stk_orig: return
        for item in self.detalle_venta:
            if item[0] == prod: item[2] = n_cant; item[3] = item[1] * n_cant; break
        self.actualizar_tabla_ventas(); self.limpiar_campos_producto_venta()

    def eliminar_detalle(self):
        sel = self.tabla_ventas.selection()
        if sel:
            self.detalle_venta = [f for f in self.detalle_venta if f[0] != self.tabla_ventas.item(sel[0])["values"][0]]
            self.actualizar_tabla_ventas(); self.limpiar_campos_producto_venta()

    def generar_venta(self):
        cod, cli = self.txtCodigoVenta.get(), self.cmbClientes.get().strip()
        if not cli or not self.detalle_venta: return
        with sqlite3.connect(self.db_name) as conn:
            cursor = conn.cursor()
            for prod, prec, cant, sub in self.detalle_venta: cursor.execute("UPDATE productos SET stock = stock - ? WHERE nombre = ?", (cant, prod))
            tot = sum(f[3] for f in self.detalle_venta)
            cursor.execute("INSERT INTO ventas VALUES (?, ?, ?, ?, ?)", (cod, cli, datetime.now().strftime("%d/%m/%Y"), tot, "PAGADO"))
            conn.commit()

        self.venta_actual_codigo = cod
        txt_b = f"====================================\n          BOLETA DE VENTA          \n====================================\nNro. Venta: {cod}\nFecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}\nCliente: {cli}\n------------------------------------\n"
        for prod, prec, cant, sub in self.detalle_venta: txt_b += f"{prod} x{cant} -> S/. {sub:.2f}\n"
        txt_b += f"------------------------------------\nTOTAL PAGADO: S/. {tot:.2f}\n====================================\n"
        
        messagebox.showinfo("Éxito", f"Venta {cod} procesada.")
        self.mostrar_boleta(txt_b); self.limpiar_venta()

    # =========================================================
    # LÓGICA REPORTES
    # =========================================================
    def actualizar_combo_reportes(self):
        with sqlite3.connect(self.db_name) as conn: self.cmbFiltroClientes['values'] = [r[0] for r in conn.cursor().execute("SELECT DISTINCT cliente FROM ventas").fetchall()]

    def actualizar_reportes(self):
        for item in self.tabla_reportes.get_children(): self.tabla_reportes.delete(item)
        self.cmbFiltroClientes.set("")
        with sqlite3.connect(self.db_name) as conn:
            for row in conn.cursor().execute("SELECT * FROM ventas").fetchall(): self.tabla_reportes.insert("", tk.END, values=(row[0], row[1], row[2], f"S/. {row[3]:.2f}", row[4]))

    def filtrar_reportes(self):
        cli = self.cmbFiltroClientes.get()
        if not cli: return
        for item in self.tabla_reportes.get_children(): self.tabla_reportes.delete(item)
        with sqlite3.connect(self.db_name) as conn:
            for row in conn.cursor().execute("SELECT * FROM ventas WHERE cliente=?", (cli,)).fetchall(): self.tabla_reportes.insert("", tk.END, values=(row[0], row[1], row[2], f"S/. {row[3]:.2f}", row[4]))

if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaVentas(root)
    root.mainloop()