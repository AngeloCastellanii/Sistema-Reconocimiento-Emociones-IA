"""
Frame de reportes y estadísticas.
Muestra gráficos de emociones y permite exportar datos.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os


class ReportsFrame(ctk.CTkFrame):
    """Frame para reportes y estadísticas."""
    
    def __init__(self, parent, db_manager):
        """
        Inicializa el frame de reportes.
        
        Args:
            parent: Widget padre
            db_manager: Instancia del gestor de base de datos
        """
        super().__init__(parent)
        
        self.db_manager = db_manager
        self.current_figure = None
        self.canvas = None
        
        # Crear interfaz
        self.create_widgets()
        self.load_data()
    
    def create_widgets(self):
        """Crea los widgets de la interfaz."""
        # Título
        title_label = ctk.CTkLabel(
            self,
            text="Reportes y Estadísticas",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)
        
        # Frame principal con controles y gráfico
        main_content = ctk.CTkFrame(self)
        main_content.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Panel de controles
        self.create_controls_panel(main_content)
        
        # Panel de gráfico
        self.create_chart_panel(main_content)
    
    def create_controls_panel(self, parent):
        """Crea el panel de controles."""
        controls_frame = ctk.CTkFrame(parent)
        controls_frame.pack(side="left", fill="y", padx=(0, 10))
        
        # Título de controles
        controls_title = ctk.CTkLabel(
            controls_frame,
            text="Controles de Reporte",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        controls_title.pack(pady=10)
        
        # Selección de persona
        person_frame = ctk.CTkFrame(controls_frame)
        person_frame.pack(fill="x", padx=20, pady=10)
        
        person_label = ctk.CTkLabel(person_frame, text="Seleccionar Persona:")
        person_label.pack(anchor="w", pady=(10, 5))
        
        self.person_combo = ctk.CTkComboBox(
            person_frame,
            width=250,
            command=self.on_person_selected
        )
        self.person_combo.pack(fill="x", pady=(0, 10))
        
        # Tipo de gráfico
        chart_frame = ctk.CTkFrame(controls_frame)
        chart_frame.pack(fill="x", padx=20, pady=10)
        
        chart_label = ctk.CTkLabel(chart_frame, text="Tipo de Gráfico:")
        chart_label.pack(anchor="w", pady=(10, 5))
        
        self.chart_type_combo = ctk.CTkComboBox(
            chart_frame,
            values=["Barras", "Circular", "Líneas"],
            width=250,
            command=self.on_chart_type_changed
        )
        self.chart_type_combo.set("Barras")
        self.chart_type_combo.pack(fill="x", pady=(0, 10))
        
        # Botones de acción
        action_frame = ctk.CTkFrame(controls_frame)
        action_frame.pack(fill="x", padx=20, pady=10)
        
        self.generate_btn = ctk.CTkButton(
            action_frame,
            text="Generar Gráfico",
            command=self.generate_chart,
            width=200,
            height=40
        )
        self.generate_btn.pack(pady=10)
        
        self.refresh_btn = ctk.CTkButton(
            action_frame,
            text="Actualizar Datos",
            command=self.refresh_data,
            width=200,
            height=30
        )
        self.refresh_btn.pack(pady=5)
        
        self.export_btn = ctk.CTkButton(
            action_frame,
            text="Exportar CSV",
            command=self.export_to_csv,
            width=200,
            height=30
        )
        self.export_btn.pack(pady=5)
        
        # Estadísticas generales
        stats_frame = ctk.CTkFrame(controls_frame)
        stats_frame.pack(fill="x", padx=20, pady=10)
        
        stats_title = ctk.CTkLabel(
            stats_frame,
            text="Estadísticas Generales",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        stats_title.pack(pady=10)
        
        self.stats_label = ctk.CTkLabel(
            stats_frame,
            text="Cargando estadísticas...",
            font=ctk.CTkFont(size=12),
            justify="left"
        )
        self.stats_label.pack(pady=10)
    
    def create_chart_panel(self, parent):
        """Crea el panel del gráfico."""
        chart_frame = ctk.CTkFrame(parent)
        chart_frame.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        # Título del gráfico
        chart_title = ctk.CTkLabel(
            chart_frame,
            text="Gráfico de Emociones",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        chart_title.pack(pady=10)
        
        # Frame para el gráfico
        self.chart_display_frame = ctk.CTkFrame(chart_frame)
        self.chart_display_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Label inicial
        self.chart_label = ctk.CTkLabel(
            self.chart_display_frame,
            text="Selecciona una persona y genera un gráfico",
            font=ctk.CTkFont(size=16)
        )
        self.chart_label.pack(expand=True)
    
    def load_data(self):
        """Carga los datos de la base de datos."""
        try:
            # Obtener todas las personas
            persons = self.db_manager.get_all_persons()
            
            # Actualizar combo de personas
            person_names = ["Todas las personas"] + [f"{nombre} {apellido}" for _, nombre, apellido, _, _, _ in persons]
            self.person_combo.configure(values=person_names)
            
            if person_names:
                self.person_combo.set(person_names[0])
            
            # Actualizar estadísticas generales
            self.update_general_stats()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar datos: {str(e)}")
    
    def update_general_stats(self):
        """Actualiza las estadísticas generales."""
        try:
            stats = self.db_manager.get_general_stats()
            
            stats_text = f"""
Total de personas registradas: {stats['total_personas']}
Total de detecciones: {stats['total_detecciones']}
Emoción más detectada: {stats['emocion_mas_detectada'] or 'N/A'}

Distribución de emociones:
"""
            
            for emotion, count in stats['emociones_stats'].items():
                percentage = (count / stats['total_detecciones'] * 100) if stats['total_detecciones'] > 0 else 0
                stats_text += f"• {emotion}: {count} ({percentage:.1f}%)\n"
            
            self.stats_label.configure(text=stats_text)
            
        except Exception as e:
            self.stats_label.configure(text=f"Error al cargar estadísticas: {str(e)}")
    
    def on_person_selected(self, selected_person):
        """Maneja la selección de persona."""
        pass  # Se puede implementar lógica adicional si es necesario
    
    def on_chart_type_changed(self, chart_type):
        """Maneja el cambio de tipo de gráfico."""
        pass  # Se puede implementar lógica adicional si es necesario
    
    def generate_chart(self):
        """Genera el gráfico según la selección."""
        try:
            selected_person = self.person_combo.get()
            chart_type = self.chart_type_combo.get()
            
            if not selected_person:
                messagebox.showerror("Error", "Selecciona una persona")
                return
            
            # Obtener datos según la selección
            if selected_person == "Todas las personas":
                data = self.get_all_persons_data()
                title = "Emociones de Todas las Personas"
            else:
                data = self.get_person_data(selected_person)
                title = f"Emociones de {selected_person}"
            
            if not data:
                messagebox.showwarning("Advertencia", "No hay datos disponibles para generar el gráfico")
                return
            
            # Generar gráfico
            self.create_chart(data, title, chart_type)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al generar gráfico: {str(e)}")
    
    def get_all_persons_data(self):
        """Obtiene datos de todas las personas agrupados por persona."""
        try:
            persons = self.db_manager.get_all_persons()
            person_data = {}
            
            for person_id, nombre, apellido, cedula, _, _ in persons:
                person_name = f"{nombre} {apellido}"
                emotion_stats = self.db_manager.get_emotion_stats_by_person(person_id)
                
                # Sumar todas las emociones de esta persona
                total_detections = sum(emotion_stats.values())
                person_data[person_name] = total_detections
            
            return person_data
        except Exception as e:
            print(f"Error obteniendo datos de todas las personas: {e}")
            return {}
    
    def get_person_data(self, person_name):
        """Obtiene datos de una persona específica."""
        try:
            # Buscar el ID de la persona
            persons = self.db_manager.get_all_persons()
            person_id = None
            
            for pid, nombre, apellido, _, _, _ in persons:
                if f"{nombre} {apellido}" == person_name:
                    person_id = pid
                    break
            
            if person_id is None:
                return {}
            
            # Obtener estadísticas de emociones
            return self.db_manager.get_emotion_stats_by_person(person_id)
            
        except Exception as e:
            print(f"Error obteniendo datos de persona: {e}")
            return {}
    
    def get_person_colors(self, person_names):
        """Asigna colores únicos a cada persona."""
        # Paleta de colores distintivos
        color_palette = [
            '#FF6B6B',  # Rojo coral
            '#4ECDC4',  # Turquesa
            '#45B7D1',  # Azul cielo
            '#96CEB4',  # Verde menta
            '#FFEAA7',  # Amarillo suave
            '#DDA0DD',  # Violeta
            '#98D8C8',  # Verde agua
            '#FFB347',  # Naranja
            '#87CEEB',  # Azul claro
            '#F0E68C',  # Caqui
            '#FFA07A',  # Salmón
            '#20B2AA',  # Verde mar
            '#DDA0DD',  # Ciruela
            '#F5DEB3',  # Trigo
            '#FF69B4'   # Rosa caliente
        ]
        
        person_colors = {}
        for i, person_name in enumerate(person_names):
            person_colors[person_name] = color_palette[i % len(color_palette)]
        
        return person_colors
    
    def create_chart(self, data, title, chart_type):
        """Crea el gráfico."""
        try:
            # Limpiar gráfico anterior
            if self.canvas:
                self.canvas.get_tk_widget().destroy()
            
            # Limpiar leyenda anterior
            if hasattr(self, 'legend_frame'):
                self.legend_frame.destroy()
            
            # Crear nueva figura
            fig, ax = plt.subplots(figsize=(10, 6))
            
            categories = list(data.keys())
            counts = list(data.values())
            
            # Determinar si es gráfico general (por persona) o individual (por emoción)
            is_general_chart = "Todas las personas" in title
            
            if is_general_chart:
                # Colores únicos por persona
                person_colors = self.get_person_colors(categories)
                colors = [person_colors[person] for person in categories]
                
                # Configurar título y etiquetas
                ax.set_ylabel('Total de Detecciones')
                ax.set_xlabel('Personas')
                
            else:
                # Colores por emoción para gráficos individuales
                emotion_colors = {
                    'Enojado': '#FF6B6B',
                    'Disgusto': '#4ECDC4',
                    'Miedo': '#45B7D1',
                    'Felicidad': '#96CEB4',
                    'Tristeza': '#FFEAA7',
                    'Sorpresa': '#DDA0DD',
                    'Neutral': '#98D8C8'
                }
                
                colors = [emotion_colors.get(emotion, '#95A5A6') for emotion in categories]
                ax.set_ylabel('Cantidad de Detecciones')
                ax.set_xlabel('Emociones')
            
            # Generar gráfico según el tipo
            if chart_type == "Barras":
                bars = ax.bar(categories, counts, color=colors)
                
                # Añadir valores en las barras
                for bar, count in zip(bars, counts):
                    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
                           str(count), ha='center', va='bottom')
                
            elif chart_type == "Circular":
                wedges, texts, autotexts = ax.pie(counts, labels=categories, colors=colors, 
                                                  autopct='%1.1f%%', startangle=90)
                
                # Mejorar la apariencia del texto
                for autotext in autotexts:
                    autotext.set_color('white')
                    autotext.set_fontweight('bold')
                
            elif chart_type == "Líneas":
                ax.plot(categories, counts, marker='o', linewidth=2, markersize=8)
                ax.set_ylabel('Cantidad de Detecciones')
                ax.set_xlabel('Emociones' if not is_general_chart else 'Personas')
            
            # Configurar título y estilo
            ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
            ax.grid(True, alpha=0.3)
            
            # Rotar etiquetas del eje x si es necesario
            if chart_type in ["Barras", "Líneas"]:
                plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
            
            plt.tight_layout()
            
            # Crear canvas para Tkinter
            self.canvas = FigureCanvasTkAgg(fig, self.chart_display_frame)
            self.canvas.draw()
            self.canvas.get_tk_widget().pack(fill="both", expand=True)
            
            # Ocultar el label inicial
            self.chart_label.pack_forget()
            
            # Crear leyenda si es gráfico general
            if is_general_chart:
                self.create_person_legend(person_colors)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al crear gráfico: {str(e)}")
    
    def create_person_legend(self, person_colors):
        """Crea una leyenda con los colores asignados a cada persona."""
        try:
            # Crear frame para la leyenda
            self.legend_frame = ctk.CTkFrame(self.chart_display_frame)
            self.legend_frame.pack(fill="x", pady=10)
            
            legend_title = ctk.CTkLabel(
                self.legend_frame,
                text="Colores Asignados por Persona:",
                font=ctk.CTkFont(size=14, weight="bold")
            )
            legend_title.pack(pady=5)
            
            # Crear frame para los elementos de la leyenda
            legend_items_frame = ctk.CTkFrame(self.legend_frame)
            legend_items_frame.pack(fill="x", padx=10, pady=5)
            
            # Agregar elementos de la leyenda
            for person_name, color in person_colors.items():
                item_frame = ctk.CTkFrame(legend_items_frame)
                item_frame.pack(side="left", padx=5, pady=2)
                
                # Cuadrado de color
                color_label = ctk.CTkLabel(
                    item_frame,
                    text="  ",
                    width=20,
                    height=20,
                    fg_color=color
                )
                color_label.pack(side="left", padx=2)
                
                # Nombre de la persona
                name_label = ctk.CTkLabel(
                    item_frame,
                    text=person_name,
                    font=ctk.CTkFont(size=12)
                )
                name_label.pack(side="left", padx=2)
                
        except Exception as e:
            print(f"Error creando leyenda: {e}")
    
    def refresh_data(self):
        """Actualiza los datos."""
        self.load_data()
        messagebox.showinfo("Éxito", "Datos actualizados correctamente")
    
    def export_to_csv(self):
        """Exporta los datos a un archivo CSV."""
        try:
            # Solicitar ubicación del archivo
            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                title="Guardar archivo CSV"
            )
            
            if not file_path:
                return
            
            # Exportar datos
            success = self.db_manager.export_detections_to_csv(file_path)
            
            if success:
                messagebox.showinfo("Éxito", f"Datos exportados correctamente a:\n{file_path}")
            else:
                messagebox.showerror("Error", "Error al exportar los datos")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al exportar: {str(e)}")
    
    def cleanup(self):
        """Limpia recursos al cerrar el frame."""
        if self.canvas:
            self.canvas.get_tk_widget().destroy()
