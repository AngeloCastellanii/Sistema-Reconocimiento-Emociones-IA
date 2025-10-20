"""
Ventana principal de la aplicación de reconocimiento facial.
Maneja la navegación entre diferentes módulos del sistema.
"""

import customtkinter as ctk
from tkinter import messagebox
import sys
import os

# Agregar el directorio raíz al path para importaciones
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.database import DatabaseManager
from core.recognition import FacialRecognitionEngine
from gui.registration_frame import RegistrationFrame
from gui.detection_frame import DetectionFrame
from gui.reports_frame import ReportsFrame


class MainWindow:
    """Ventana principal de la aplicación."""
    
    def __init__(self):
        """Inicializa la ventana principal."""
        # Configurar tema de CustomTkinter
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Crear ventana principal
        self.root = ctk.CTk()
        self.root.title("Sistema de Reconocimiento Facial con Análisis de Emociones")
        self.root.geometry("1200x800")
        self.root.minsize(1000, 700)
        
        # Configurar el ícono (si existe)
        try:
            self.root.iconbitmap("assets/icon.ico")
        except:
            pass  # Si no existe el ícono, continuar sin él
        
        # Inicializar componentes del sistema
        self.db_manager = DatabaseManager()
        self.recognition_engine = FacialRecognitionEngine(self.db_manager)
        
        # Variables de control
        self.current_frame = None
        
        # Crear interfaz
        self.create_widgets()
        self.show_home_frame()
        
        # Configurar cierre de ventana
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def create_widgets(self):
        """Crea los widgets de la interfaz principal."""
        # Frame principal
        self.main_frame = ctk.CTkFrame(self.root)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Crear barra de navegación
        self.create_navigation_bar()
        
        # Frame de contenido
        self.content_frame = ctk.CTkFrame(self.main_frame)
        self.content_frame.pack(fill="both", expand=True, padx=10, pady=(10, 0))
        
        # Frame de inicio
        self.create_home_frame()
        
        # Crear frames de módulos
        self.registration_frame = RegistrationFrame(
            self.content_frame, 
            self.recognition_engine
        )
        
        self.detection_frame = DetectionFrame(
            self.content_frame, 
            self.recognition_engine
        )
        
        self.reports_frame = ReportsFrame(
            self.content_frame, 
            self.db_manager
        )
    
    def create_navigation_bar(self):
        """Crea la barra de navegación."""
        nav_frame = ctk.CTkFrame(self.main_frame)
        nav_frame.pack(fill="x", padx=10, pady=(0, 10))
        
        # Título de la aplicación
        title_label = ctk.CTkLabel(
            nav_frame, 
            text="Sistema de Reconocimiento Facial", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(side="left", padx=20, pady=10)
        
        # Botones de navegación
        buttons_frame = ctk.CTkFrame(nav_frame)
        buttons_frame.pack(side="right", padx=20, pady=10)
        
        self.home_btn = ctk.CTkButton(
            buttons_frame,
            text="Inicio",
            command=self.show_home_frame,
            width=100
        )
        self.home_btn.pack(side="left", padx=5)
        
        self.register_btn = ctk.CTkButton(
            buttons_frame,
            text="Registrar Persona",
            command=self.show_registration_frame,
            width=120
        )
        self.register_btn.pack(side="left", padx=5)
        
        self.detection_btn = ctk.CTkButton(
            buttons_frame,
            text="Reconocimiento",
            command=self.show_detection_frame,
            width=120
        )
        self.detection_btn.pack(side="left", padx=5)
        
        self.reports_btn = ctk.CTkButton(
            buttons_frame,
            text="Reportes",
            command=self.show_reports_frame,
            width=100
        )
        self.reports_btn.pack(side="left", padx=5)
        
        self.clear_all_btn = ctk.CTkButton(
            buttons_frame,
            text="Limpiar Todo",
            command=self.clear_all_data,
            width=100,
            fg_color="#FF6B6B",
            hover_color="#FF5252"
        )
        self.clear_all_btn.pack(side="left", padx=5)
    
    def create_home_frame(self):
        """Crea el frame de inicio."""
        self.home_frame = ctk.CTkFrame(self.content_frame)
        
        # Título de bienvenida
        welcome_label = ctk.CTkLabel(
            self.home_frame,
            text="Bienvenido al Sistema de Reconocimiento Facial",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        welcome_label.pack(pady=50)
        
        # Descripción
        desc_text = """
        Este sistema permite:
        • Registrar nuevas personas capturando su rostro
        • Reconocer personas en tiempo real usando la cámara
        • Analizar emociones faciales (7 categorías básicas)
        • Generar reportes y estadísticas de uso
        • Exportar datos a formato CSV
        """
        
        desc_label = ctk.CTkLabel(
            self.home_frame,
            text=desc_text,
            font=ctk.CTkFont(size=16),
            justify="left"
        )
        desc_label.pack(pady=20)
        
        # Estadísticas rápidas
        stats_frame = ctk.CTkFrame(self.home_frame)
        stats_frame.pack(pady=30, padx=50, fill="x")
        
        stats_title = ctk.CTkLabel(
            stats_frame,
            text="Estadísticas del Sistema",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        stats_title.pack(pady=10)
        
        # Obtener estadísticas
        stats = self.db_manager.get_general_stats()
        
        stats_text = f"""
        Personas registradas: {stats['total_personas']}
        Total de detecciones: {stats['total_detecciones']}
        Emoción más detectada: {stats['emocion_mas_detectada'] or 'N/A'}
        """
        
        stats_label = ctk.CTkLabel(
            stats_frame,
            text=stats_text,
            font=ctk.CTkFont(size=14)
        )
        stats_label.pack(pady=10)
        
        # Botones de acceso rápido
        quick_access_frame = ctk.CTkFrame(self.home_frame)
        quick_access_frame.pack(pady=30, padx=50, fill="x")
        
        quick_title = ctk.CTkLabel(
            quick_access_frame,
            text="Acceso Rápido",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        quick_title.pack(pady=10)
        
        quick_buttons_frame = ctk.CTkFrame(quick_access_frame)
        quick_buttons_frame.pack(pady=10)
        
        quick_register_btn = ctk.CTkButton(
            quick_buttons_frame,
            text="Registrar Nueva Persona",
            command=self.show_registration_frame,
            width=200,
            height=40
        )
        quick_register_btn.pack(side="left", padx=10, pady=10)
        
        quick_detection_btn = ctk.CTkButton(
            quick_buttons_frame,
            text="Iniciar Reconocimiento",
            command=self.show_detection_frame,
            width=200,
            height=40
        )
        quick_detection_btn.pack(side="left", padx=10, pady=10)
        
        quick_reports_btn = ctk.CTkButton(
            quick_buttons_frame,
            text="Ver Reportes",
            command=self.show_reports_frame,
            width=200,
            height=40
        )
        quick_reports_btn.pack(side="left", padx=10, pady=10)
    
    def show_home_frame(self):
        """Muestra el frame de inicio."""
        self.hide_current_frame()
        self.home_frame.pack(fill="both", expand=True)
        self.current_frame = self.home_frame
        self.update_button_states("home")
    
    def show_registration_frame(self):
        """Muestra el frame de registro."""
        self.hide_current_frame()
        self.registration_frame.pack(fill="both", expand=True)
        self.current_frame = self.registration_frame
        self.update_button_states("registration")
    
    def show_detection_frame(self):
        """Muestra el frame de detección."""
        self.hide_current_frame()
        self.detection_frame.pack(fill="both", expand=True)
        self.current_frame = self.detection_frame
        self.update_button_states("detection")
    
    def show_reports_frame(self):
        """Muestra el frame de reportes."""
        self.hide_current_frame()
        self.reports_frame.pack(fill="both", expand=True)
        self.current_frame = self.reports_frame
        self.update_button_states("reports")
    
    def hide_current_frame(self):
        """Oculta el frame actual."""
        if self.current_frame:
            self.current_frame.pack_forget()
    
    def update_button_states(self, active_frame):
        """Actualiza el estado de los botones de navegación."""
        buttons = [self.home_btn, self.register_btn, self.detection_btn, self.reports_btn]
        
        for btn in buttons:
            btn.configure(fg_color=("gray75", "gray25"))
        
        if active_frame == "home":
            self.home_btn.configure(fg_color=("gray40", "gray40"))
        elif active_frame == "registration":
            self.register_btn.configure(fg_color=("gray40", "gray40"))
        elif active_frame == "detection":
            self.detection_btn.configure(fg_color=("gray40", "gray40"))
        elif active_frame == "reports":
            self.reports_btn.configure(fg_color=("gray40", "gray40"))
    
    def clear_all_data(self):
        """Limpia toda la base de datos."""
        # Obtener estadísticas actuales
        stats = self.db_manager.get_general_stats()
        total_personas = stats['total_personas']
        total_detecciones = stats['total_detecciones']
        
        if total_personas == 0 and total_detecciones == 0:
            messagebox.showinfo("Información", "No hay datos para eliminar.")
            return
        
        # Confirmar eliminación
        confirm = messagebox.askyesno(
            "Confirmar Eliminación Completa",
            f"¿Estás seguro de que quieres eliminar TODOS los datos?\n\n"
            f"Esto eliminará:\n"
            f"• {total_personas} personas registradas\n"
            f"• {total_detecciones} registros de detecciones\n\n"
            f"Esta acción NO se puede deshacer.",
            icon="warning"
        )
        
        if confirm:
            try:
                # Limpiar toda la base de datos
                success = self.db_manager.clear_all_data()
                
                if success:
                    messagebox.showinfo("Éxito", "Todos los datos han sido eliminados exitosamente.")
                    
                    # Recargar rostros conocidos en el motor de reconocimiento
                    self.recognition_engine.load_known_faces()
                    
                    # Actualizar estadísticas en el frame de inicio
                    self.update_home_stats()
                    
                    # Si estamos en el frame de registro, actualizar la lista
                    if hasattr(self, 'registration_frame') and self.current_frame == self.registration_frame:
                        self.registration_frame.refresh_persons_list()
                    
                    # Si estamos en el frame de reportes, actualizar
                    if hasattr(self, 'reports_frame') and self.current_frame == self.reports_frame:
                        self.reports_frame.refresh_data()
                        
                else:
                    messagebox.showerror("Error", "No se pudieron eliminar todos los datos.")
                    
            except Exception as e:
                messagebox.showerror("Error", f"Error al eliminar datos: {str(e)}")
    
    def update_home_stats(self):
        """Actualiza las estadísticas en el frame de inicio."""
        try:
            # Obtener nuevas estadísticas
            stats = self.db_manager.get_general_stats()
            
            stats_text = f"""
            Personas registradas: {stats['total_personas']}
            Total de detecciones: {stats['total_detecciones']}
            Emoción más detectada: {stats['emocion_mas_detectada'] or 'N/A'}
            """
            
            # Buscar y actualizar el label de estadísticas
            for widget in self.home_frame.winfo_children():
                if isinstance(widget, ctk.CTkFrame):
                    for child in widget.winfo_children():
                        if isinstance(child, ctk.CTkLabel) and "Personas registradas:" in child.cget("text"):
                            child.configure(text=stats_text)
                            break
        except Exception as e:
            print(f"Error actualizando estadísticas: {e}")
    
    def on_closing(self):
        """Maneja el cierre de la aplicación."""
        # Detener cualquier proceso en ejecución
        if hasattr(self, 'detection_frame'):
            self.detection_frame.stop_detection()
        
        # Cerrar la ventana
        self.root.destroy()
    
    def run(self):
        """Inicia el bucle principal de la aplicación."""
        self.root.mainloop()


if __name__ == "__main__":
    app = MainWindow()
    app.run()
