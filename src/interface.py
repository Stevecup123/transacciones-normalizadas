import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import json
import os
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
import threading

from .normalizer import TransactionNormalizer
from .validator import TransactionValidator
from .metrics import MetricsCalculator

class TransactionApp:
    def __init__(self, root):
        self.root = root
        self.root.title("📊 Sistema de Normalización de Transacciones")
        self.root.geometry("1400x800")
        self.root.state('zoomed')
        self.root.configure(bg='#f0f4f8')
        
        self.setup_styles()
        
        self.normalizer = TransactionNormalizer()
        self.validator = TransactionValidator()
        self.metrics = MetricsCalculator()
        
        self.transactions = []
        self.valid_transactions = []
        self.invalid_transactions = []
        self.errors = []
        self.metrics_data = {}
        self.current_view = "summary"
        
        self.create_widgets()
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#34495e',
            'success': '#27ae60',
            'danger': '#e74c3c',
            'warning': '#f39c12',
            'info': '#3498db',
            'light': '#ecf0f1',
            'white': '#ffffff',
            'shadow': '#bdc3c7'
        }
        
        style.configure('Primary.TButton', 
                       background=self.colors['primary'],
                       foreground='white',
                       font=('Segoe UI', 10, 'bold'),
                       padding=10)
        style.map('Primary.TButton',
                 background=[('active', self.colors['secondary'])])
        
        style.configure('Card.TFrame', 
                       background='white',
                       relief='raised',
                       borderwidth=1)
        
        style.configure('Metric.TLabel', 
                       font=('Segoe UI', 24, 'bold'),
                       background='white')
        style.configure('MetricTitle.TLabel', 
                       font=('Segoe UI', 10),
                       background='white',
                       foreground='#7f8c8d')
        
    def create_widgets(self):
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        self.create_header(main_container)
        self.create_metric_cards(main_container)
        self.create_tabs(main_container)
        self.create_status_bar(main_container)
    
    def create_header(self, parent):
        header_frame = tk.Frame(parent, bg='white', relief='raised', bd=1)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(header_frame, 
                              text="📊 SISTEMA DE NORMALIZACIÓN DE TRANSACCIONES",
                              font=('Segoe UI', 18, 'bold'),
                              fg='#2c3e50',
                              bg='white')
        title_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        subtitle_label = tk.Label(header_frame,
                                 text="Multifuente | Validación | Métricas",
                                 font=('Segoe UI', 10),
                                 fg='#7f8c8d',
                                 bg='white')
        subtitle_label.pack(side=tk.LEFT, padx=10, pady=15)
        
        action_frame = tk.Frame(header_frame, bg='white')
        action_frame.pack(side=tk.RIGHT, padx=20, pady=10)
        
        buttons = [
            ("📁 Automático", self.load_auto_file, '#2ecc71'),
            ("📂 Manual", self.load_manual_file, '#3498db'),
            ("💾 Descargar", self.download_normalized, '#f39c12'),
            ("📊 Gráficos", self.show_graphs, '#9b59b6')
        ]
        
        for text, command, color in buttons:
            btn = tk.Button(action_frame,
                           text=text,
                           command=command,
                           font=('Segoe UI', 9, 'bold'),
                           bg=color,
                           fg='white',
                           padx=15,
                           pady=8,
                           relief='flat',
                           cursor='hand2')
            btn.pack(side=tk.LEFT, padx=5)
            
            btn.bind('<Enter>', lambda e, b=btn, c=color: b.configure(bg=self.darken_color(c)))
            btn.bind('<Leave>', lambda e, b=btn, c=color: b.configure(bg=c))
    
    def darken_color(self, color):
        return color
    
    def create_metric_cards(self, parent):
        cards_frame = tk.Frame(parent, bg='#f0f4f8')
        cards_frame.pack(fill=tk.X, pady=(0, 15))
        
        metrics = [
            ("📦 Total Items", "0", '#3498db'),
            ("✅ Válidas", "0", '#2ecc71'),
            ("❌ Inválidas", "0", '#e74c3c'),
            ("💰 Total Monto", "$0.00", '#f39c12')
        ]
        
        self.metric_labels = []
        
        for title, value, color in metrics:
            card = tk.Frame(cards_frame, bg='white', relief='raised', bd=1)
            card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
            
            title_frame = tk.Frame(card, bg='white')
            title_frame.pack(fill=tk.X, padx=15, pady=(10, 0))
            
            tk.Label(title_frame,
                    text=title,
                    font=('Segoe UI', 10),
                    fg='#7f8c8d',
                    bg='white').pack(side=tk.LEFT)
            
            value_label = tk.Label(card,
                                  text=value,
                                  font=('Segoe UI', 28, 'bold'),
                                  fg=color,
                                  bg='white')
            value_label.pack(pady=(5, 15))
            
            self.metric_labels.append(value_label)
    
    def create_tabs(self, parent):
        style = ttk.Style()
        style.configure('Custom.TNotebook', background='#f0f4f8', padding=0)
        style.configure('Custom.TNotebook.Tab', 
                       font=('Segoe UI', 10, 'bold'),
                       padding=[20, 10])
        
        self.notebook = ttk.Notebook(parent, style='Custom.TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        self.tab_summary = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_summary, text="📋 Resumen General")
        self.setup_summary_tab()
        
        self.tab_valid = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_valid, text="✅ Transacciones Válidas")
        self.setup_transactions_tab(self.tab_valid, "valid")
        
        self.tab_invalid = ttk.Frame(self.notebook)
        self.notebook.add(self.tab_invalid, text="❌ Transacciones Inválidas")
        self.setup_transactions_tab(self.tab_invalid, "invalid")
    
    def setup_summary_tab(self):
        summary_frame = ttk.Frame(self.tab_summary)
        summary_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
    
        self.info_text = tk.Text(
            summary_frame,
            font=('Consolas', 11),
            bg='white',
            fg='#2c3e50',
            wrap=tk.WORD,
            relief='flat',
            bd=1,
            state='disabled'  
        )
        
        scrollbar = ttk.Scrollbar(summary_frame, orient=tk.VERTICAL, command=self.info_text.yview)
        self.info_text.configure(yscrollcommand=scrollbar.set)
        
        self.info_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 🔥 DESBLOQUEAR TEMPORALMENTE PARA INSERTAR TEXTO
        self.info_text.configure(state='normal')
        self.show_initial_message()
        self.info_text.configure(state='disabled')  
    
    def setup_transactions_tab(self, tab, type_name):
        table_frame = ttk.Frame(tab)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        if type_name == "valid":
            columns = ('ID', 'Monto', 'Moneda', 'Fecha', 'Estado', 'Fuente', 'Cliente')
        else:
            columns = ('ID', 'Monto', 'Moneda', 'Fecha', 'Estado', 'Razón')
        
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=15)
        
        widths = [120, 100, 80, 180, 100, 100, 150] if type_name == "valid" else [120, 100, 80, 180, 100, 250]
        for i, col in enumerate(columns):
            tree.heading(col, text=col)
            tree.column(col, width=widths[i] if i < len(widths) else 120, anchor='center')
        
        v_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=tree.xview)
        tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
        
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        if type_name == "valid":
            self.valid_tree = tree
        else:
            self.invalid_tree = tree
    
    def create_status_bar(self, parent):
        status_frame = tk.Frame(parent, bg='white', relief='sunken', bd=1)
        status_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.status_label = tk.Label(
            status_frame,
            text="✅ Listo para procesar archivos",
            font=('Segoe UI', 9),
            fg='#7f8c8d',
            bg='white',
            padx=10,
            pady=5
        )
        self.status_label.pack(side=tk.LEFT)
        
        now = datetime.now().strftime("%Y-%m-%d %H:%M")
        tk.Label(
            status_frame,
            text=f"🕐 {now}",
            font=('Segoe UI', 9),
            fg='#7f8c8d',
            bg='white',
            padx=10,
            pady=5
        ).pack(side=tk.RIGHT)
    
    def show_initial_message(self):
        self.info_text.delete('1.0', tk.END)
        message = """
📊 SISTEMA DE NORMALIZACIÓN DE TRANSACCIONES

═══════════════════════════════════════════════════════════════════

📌 INSTRUCCIONES:

  1. Haz clic en "📁 Automático" para usar el archivo de prueba
  2. O selecciona "📂 Manual" para cargar tu propio archivo JSON
  3. Una vez cargado, verás las métricas y estadísticas aquí
  4. Navega por las pestañas para explorar los datos

📊 MÉTRICAS DISPONIBLES:

  • Total de transacciones procesadas
  • Distribución por estado (Éxito/Fallido/Pendiente)
  • Distribución por moneda
  • Categorías más comunes
  • Rangos de fechas
  • Totales y promedios

⚡ Los datos se normalizarán automáticamente siguiendo las reglas de negocio

═══════════════════════════════════════════════════════════════════

💡 Presiona "📁 Automático" para comenzar
"""
        self.info_text.insert('1.0', message)
        self.update_status("✅ Listo para procesar archivos")
    
    def update_status(self, message):
        if hasattr(self, 'status_label') and self.status_label:
            self.status_label.config(text=message)
            self.root.update()
    
    def update_metrics(self):
        if not self.metrics_data:
            return
        
        total = self.summary_data['total_transactions']
        valid = self.summary_data['valid_transactions']
        invalid = self.summary_data['invalid_transactions']
        total_amount = self.metrics_data['total_amount']
        
        values = [
            f"{total}",
            f"{valid}",
            f"{invalid}",
            f"${total_amount:,.2f}"
        ]
        
        for i, label in enumerate(self.metric_labels):
            label.config(text=values[i] if i < len(values) else "0")
    
    def load_auto_file(self):
        try:
            self.update_status("📂 Cargando archivo de prueba...")
            
            if not os.path.exists('data/transactions.json'):
                messagebox.showerror("Error", "Archivo data/transactions.json no encontrado")
                return
            
            with open('data/transactions.json', 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.process_data(data)
            self.update_status(f"✅ Archivo automático cargado: {len(data)} transacciones")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar archivo automático: {str(e)}")
            self.update_status("❌ Error al cargar archivo automático")
    
    def load_manual_file(self):
        try:
            file_path = filedialog.askopenfilename(
                title="Seleccionar archivo JSON",
                filetypes=[("Archivos JSON", "*.json"), ("Todos los archivos", "*.*")]
            )
            
            if not file_path:
                return
            
            self.update_status(f"📂 Cargando archivo: {os.path.basename(file_path)}...")
            
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.process_data(data)
            self.update_status(f"✅ Archivo cargado: {os.path.basename(file_path)} - {len(data)} transacciones")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar archivo: {str(e)}")
            self.update_status("❌ Error al cargar archivo")
    
    def process_data(self, data):
        try:
            self.update_status("🔄 Normalizando transacciones...")
            self.transactions = self.normalizer.normalize_transactions(data)
            
            self.update_status("✅ Validando transacciones...")
            self.valid_transactions, self.invalid_transactions, self.errors = \
                self.validator.validate_transactions(self.transactions)
            
            self.update_status("📊 Calculando métricas...")
            self.metrics_data = self.metrics.calculate_metrics(self.valid_transactions)
            self.summary_data = self.metrics.get_summary(self.valid_transactions, self.invalid_transactions)
            
            self.update_summary_tab()
            self.update_valid_tab()
            self.update_invalid_tab()
            self.update_metrics()
            
            messagebox.showinfo("Éxito", f"""
            ✅ Procesamiento completado:
            - Total: {len(self.transactions)}
            - Válidas: {len(self.valid_transactions)}
            - Inválidas: {len(self.invalid_transactions)}
            """)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al procesar datos: {str(e)}")
            self.update_status("❌ Error al procesar datos")
    
    def update_summary_tab(self):
        """Actualiza la pestaña de resumen con formato perfectamente alineado"""
        # 🔥 DESBLOQUEAR PARA ACTUALIZAR
        self.info_text.configure(state='normal')
        self.info_text.delete('1.0', tk.END)
        
        if not self.metrics_data:
            self.info_text.insert('1.0', "No hay datos para mostrar")
            self.info_text.configure(state='disabled')
            return
        
        # Función para alinear a la derecha con ancho fijo
        def rjust_text(text, width=40):
            return str(text).rjust(width)
        
        # Función para alinear a la izquierda con ancho fijo
        def ljust_text(text, width=30):
            return str(text).ljust(width)
        
        # Formato perfectamente alineado
        info = f"""
📊 RESUMEN DE TRANSACCIONES
═══════════════════════════════════════════════════════════════════

📈 ESTADÍSTICAS GENERALES:
   • Total transacciones      : {rjust_text(self.summary_data['total_transactions'], 40)}
   • ✅ Transacciones válidas  : {rjust_text(f"{self.summary_data['valid_transactions']} ({self.summary_data['valid_percentage']:.1f}%)", 40)}
   • ❌ Transacciones inválidas: {rjust_text(f"{self.summary_data['invalid_transactions']} ({self.summary_data['invalid_percentage']:.1f}%)", 40)}

💰 MONTOS:
   • Monto total      : {rjust_text(f"$ {self.metrics_data['total_amount']:>13,.2f}", 40)}
   • Monto promedio   : {rjust_text(f"$ {self.metrics_data['average_amount']:>13,.2f}", 40)}
   • Total comisiones : {rjust_text(f"$ {self.metrics_data['total_fees']:>13,.2f}", 40)}
   • Total impuestos  : {rjust_text(f"$ {self.metrics_data['total_taxes']:>13,.2f}", 40)}

📊 DISTRIBUCIÓN POR ESTADO:
"""
        # Estado con alineación perfecta
        for status, count in self.metrics_data['by_status'].items():
            icon = "✅" if status == "SUCCESS" else "❌" if status == "FAILED" else "⏳"
            status_text = f"{icon} {status}"
            info += f"   {ljust_text(status_text, 30)} : {rjust_text(f'{count} transacciones', 20)}\n"
        
        info += f"""
💱 DISTRIBUCIÓN POR MONEDA:
"""
        for currency, count in self.metrics_data['by_currency'].items():
            total = self.metrics_data['total_by_currency'].get(currency, 0)
            currency_text = f"💵 {currency}"
            total_text = f"Total: $ {total:>12,.2f}"
            info += f"   {ljust_text(currency_text, 24)} : {rjust_text(f'{count} transacciones ({total_text})', 30)}\n"
        
        info += f"""
📂 DISTRIBUCIÓN POR CATEGORÍA:
"""
        for category, count in self.metrics_data['by_category'].items():
            info += f"   {ljust_text(f'📁 {category}', 30)} : {rjust_text(f'{count} transacciones', 20)}\n"
        
        info += f"""
🏢 DISTRIBUCIÓN POR FUENTE:
"""
        for source, count in self.metrics_data['by_source'].items():
            info += f"   {ljust_text(f'🔗 {source}', 30)} : {rjust_text(f'{count} transacciones', 20)}\n"
        
        if self.metrics_data['date_range']['start']:
            info += f"""
📅 RANGO DE FECHAS:
   • Inicio: {self.metrics_data['date_range']['start']}
   • Fin   : {self.metrics_data['date_range']['end']}
"""
        
        info += """
═══════════════════════════════════════════════════════════════════
"""
        
        self.info_text.insert('1.0', info)
        # 🔥 BLOQUEAR DE NUEVO - EL USUARIO NO PUEDE EDITAR
        self.info_text.configure(state='disabled')
    
    def update_valid_tab(self):
        self.valid_tree.delete(*self.valid_tree.get_children())
        
        for tx in self.valid_transactions:
            tags = ()
            if tx.get('status') == 'SUCCESS':
                tags = ('success',)
            elif tx.get('status') == 'FAILED':
                tags = ('failed',)
            
            self.valid_tree.insert('', 'end', values=(
                tx.get('id', ''),
                f"{tx.get('amount', 0):.2f}",
                tx.get('currency', ''),
                tx.get('timestamp', ''),
                tx.get('status', ''),
                tx.get('source', ''),
                tx.get('customer_name', '')
            ), tags=tags)
        
        self.valid_tree.tag_configure('success', background='#d5f5e3')
        self.valid_tree.tag_configure('failed', background='#fadbd8')
    
    def update_invalid_tab(self):
        self.invalid_tree.delete(*self.invalid_tree.get_children())
        
        for tx in self.invalid_transactions:
            self.invalid_tree.insert('', 'end', values=(
                tx.get('id', ''),
                f"{tx.get('amount', 0):.2f}",
                tx.get('currency', ''),
                tx.get('timestamp', ''),
                tx.get('status', ''),
                tx.get('reason', 'Sin razón especificada')
            ), tags=('invalid',))
        
        self.invalid_tree.tag_configure('invalid', background='#fadbd8')
    
    def download_normalized(self):
        if not self.valid_transactions and not self.invalid_transactions:
            messagebox.showwarning("Advertencia", "No hay transacciones procesadas para descargar")
            return
        
        try:
            file_path = filedialog.asksaveasfilename(
                title="Guardar JSON normalizado",
                defaultextension=".json",
                filetypes=[("Archivos JSON", "*.json")]
            )
            
            if not file_path:
                return
            
            data = {
                "metadata": {
                    "timestamp": datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "total_transactions": len(self.transactions),
                    "valid_transactions": len(self.valid_transactions),
                    "invalid_transactions": len(self.invalid_transactions)
                },
                "valid_transactions": self.valid_transactions,
                "invalid_transactions": self.invalid_transactions,
                "metrics": self.metrics_data
            }
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            messagebox.showinfo("Éxito", f"Archivo guardado en: {file_path}")
            self.update_status(f"✅ Archivo guardado: {os.path.basename(file_path)}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar archivo: {str(e)}")
    
    def show_graphs(self):
        if not self.metrics_data or not self.valid_transactions:
            messagebox.showwarning("Advertencia", "No hay datos para generar gráficos")
            return
        
        graph_window = tk.Toplevel(self.root)
        graph_window.title("📊 Análisis de Transacciones - Gráficos")
        
        screen_width = graph_window.winfo_screenwidth()
        screen_height = graph_window.winfo_screenheight()
        
        width = int(screen_width * 0.9)
        height = int(screen_height * 0.9)
        x = int((screen_width - width) / 2)
        y = int((screen_height - height) / 2)
        
        graph_window.geometry(f"{width}x{height}+{x}+{y}")
        graph_window.configure(bg='white')
        graph_window.resizable(True, True)
        
        canvas_frame = tk.Frame(graph_window, bg='white')
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        fig = Figure(figsize=(14, 10), facecolor='white', dpi=100)
        
        ax1 = fig.add_subplot(221)
        status_data = self.metrics_data.get('by_status', {})
        if status_data:
            colors_map = {'SUCCESS': '#2ecc71', 'FAILED': '#e74c3c', 'PENDING': '#f39c12'}
            colors = [colors_map.get(s, '#95a5a6') for s in status_data.keys()]
            bars = ax1.bar(status_data.keys(), status_data.values(), color=colors, edgecolor='white', linewidth=2)
            ax1.set_title('📊 Distribución por Estado', fontweight='bold', fontsize=14, pad=15)
            ax1.set_xlabel('Estado', fontweight='bold', fontsize=11)
            ax1.set_ylabel('Número de Transacciones', fontweight='bold', fontsize=11)
            ax1.grid(axis='y', alpha=0.3, linestyle='--')
            for bar in bars:
                height = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{int(height)}', ha='center', va='bottom', fontweight='bold', fontsize=12)
        
        ax2 = fig.add_subplot(222)
        currency_data = self.metrics_data.get('by_currency', {})
        if currency_data:
            colors = ['#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#e74c3c', '#1abc9c']
            wedges, texts, autotexts = ax2.pie(
                currency_data.values(),
                labels=currency_data.keys(),
                autopct='%1.1f%%',
                colors=colors[:len(currency_data)],
                startangle=90,
                shadow=True,
                explode=[0.02] * len(currency_data)
            )
            ax2.set_title('💱 Distribución por Moneda', fontweight='bold', fontsize=14, pad=15)
            for text in texts:
                text.set_fontweight('bold')
                text.set_fontsize(11)
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(10)
        
        ax3 = fig.add_subplot(223)
        total_currency = self.metrics_data.get('total_by_currency', {})
        if total_currency:
            currencies = list(total_currency.keys())
            amounts = list(total_currency.values())
            colors = ['#3498db', '#2ecc71', '#f39c12', '#9b59b6', '#e74c3c']
            bars = ax3.barh(currencies, amounts, color=colors[:len(currencies)], edgecolor='white', linewidth=2)
            ax3.set_title('💰 Total Monto por Moneda', fontweight='bold', fontsize=14, pad=15)
            ax3.set_xlabel('Total ($)', fontweight='bold', fontsize=11)
            ax3.set_ylabel('Moneda', fontweight='bold', fontsize=11)
            ax3.grid(axis='x', alpha=0.3, linestyle='--')
            for bar in bars:
                width = bar.get_width()
                ax3.text(width + (width * 0.01), bar.get_y() + bar.get_height()/2.,
                        f'${width:,.2f}', ha='left', va='center', fontweight='bold', fontsize=10)
        
        ax4 = fig.add_subplot(224)
        category_data = self.metrics_data.get('by_category', {})
        if category_data:
            top_categories = dict(sorted(category_data.items(), key=lambda x: x[1], reverse=True)[:5])
            colors = ['#9b59b6', '#8e44ad', '#a569bd', '#bb8fce', '#d2b4de']
            bars = ax4.bar(top_categories.keys(), top_categories.values(), 
                          color=colors[:len(top_categories)], edgecolor='white', linewidth=2)
            ax4.set_title('📂 Top 5 Categorías', fontweight='bold', fontsize=14, pad=15)
            ax4.set_xlabel('Categoría', fontweight='bold', fontsize=11)
            ax4.set_ylabel('Número de Transacciones', fontweight='bold', fontsize=11)
            ax4.grid(axis='y', alpha=0.3, linestyle='--')
            for bar in bars:
                height = bar.get_height()
                ax4.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                        f'{int(height)}', ha='center', va='bottom', fontweight='bold', fontsize=12)
            ax4.set_xticklabels(top_categories.keys(), rotation=15, ha='right')
        
        fig.tight_layout(pad=3.0)
        
        canvas = FigureCanvasTkAgg(fig, master=canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        btn_frame = tk.Frame(graph_window, bg='white')
        btn_frame.pack(pady=15)
        
        tk.Button(btn_frame,
                 text="✖ Cerrar Gráficos",
                 command=graph_window.destroy,
                 font=('Segoe UI', 11, 'bold'),
                 bg='#e74c3c',
                 fg='white',
                 padx=25,
                 pady=10,
                 relief='flat',
                 cursor='hand2',
                 width=20).pack(side=tk.LEFT, padx=10)
        
        tk.Button(btn_frame,
                 text="💾 Guardar Gráficos",
                 font=('Segoe UI', 11, 'bold'),
                 bg='#3498db',
                 fg='white',
                 padx=25,
                 pady=10,
                 relief='flat',
                 cursor='hand2',
                 width=20).pack(side=tk.LEFT, padx=10)