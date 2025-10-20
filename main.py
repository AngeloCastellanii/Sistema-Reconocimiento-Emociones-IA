"""
Punto de entrada principal del sistema de reconocimiento facial.
Inicia la aplicación y maneja la configuración inicial.
"""

import sys
import os
import customtkinter as ctk
from tkinter import messagebox

# Agregar el directorio raíz al path para importaciones
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from gui.main_window import MainWindow


def check_dependencies():
    """Verifica que todas las dependencias estén instaladas."""
    required_packages = [
        'cv2',
        'face_recognition', 
        'deepface',
        'customtkinter',
        'pandas',
        'matplotlib',
        'PIL'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
            elif package == 'face_recognition':
                import face_recognition
            elif package == 'deepface':
                import deepface
            elif package == 'customtkinter':
                import customtkinter
            elif package == 'pandas':
                import pandas
            elif package == 'matplotlib':
                import matplotlib
            elif package == 'PIL':
                from PIL import Image
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        error_message = f"""
Las siguientes dependencias no están instaladas:
{', '.join(missing_packages)}

Por favor, instala las dependencias ejecutando:
pip install -r requirements.txt

Si tienes problemas con dlib, consulta la documentación oficial.
        """
        
        # Mostrar error en una ventana
        root = ctk.CTk()
        root.withdraw()  # Ocultar ventana principal
        
        messagebox.showerror("Dependencias Faltantes", error_message)
        root.destroy()
        
        return False
    
    return True


def main():
    """Función principal."""
    try:
        # Verificar dependencias
        if not check_dependencies():
            return
        
        # Configurar CustomTkinter
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Crear y ejecutar la aplicación
        app = MainWindow()
        app.run()
        
    except Exception as e:
        # Mostrar error crítico
        error_message = f"""
Error crítico al iniciar la aplicación:
{str(e)}

Por favor, verifica que todas las dependencias estén instaladas correctamente.
        """
        
        try:
            root = ctk.CTk()
            root.withdraw()
            messagebox.showerror("Error Crítico", error_message)
            root.destroy()
        except:
            print(error_message)
        
        sys.exit(1)


if __name__ == "__main__":
    main()
