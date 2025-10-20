"""
Frame de detección en tiempo real.
Muestra reconocimiento facial y análisis de emociones en vivo.
"""

import customtkinter as ctk
from tkinter import messagebox
import cv2
import threading
import time
from PIL import Image, ImageTk
import numpy as np


class DetectionFrame(ctk.CTkFrame):
    """Frame para detección en tiempo real."""
    
    def __init__(self, parent, recognition_engine):
        """
        Inicializa el frame de detección.
        
        Args:
            parent: Widget padre
            recognition_engine: Instancia del motor de reconocimiento
        """
        super().__init__(parent)
        
        self.recognition_engine = recognition_engine
        self.camera = None
        self.camera_running = False
        self.detection_thread = None
        
        # Variables de control
        self.detection_enabled = False
        self.current_detections = []
        
        # Crear interfaz
        self.create_widgets()
    
    def create_widgets(self):
        """Crea los widgets de la interfaz."""
        # Título
        title_label = ctk.CTkLabel(
            self,
            text="Reconocimiento Facial en Tiempo Real",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)
        
        # Frame principal con dos columnas
        main_content = ctk.CTkFrame(self)
        main_content.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Columna izquierda - Vista de cámara
        self.create_camera_section(main_content)
        
        # Columna derecha - Información y controles
        self.create_info_section(main_content)
    
    def create_camera_section(self, parent):
        """Crea la sección de la cámara."""
        camera_frame = ctk.CTkFrame(parent)
        camera_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Título de la cámara
        camera_title = ctk.CTkLabel(
            camera_frame,
            text="Vista de Cámara",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        camera_title.pack(pady=10)
        
        # Frame para la imagen de la cámara
        self.camera_display_frame = ctk.CTkFrame(camera_frame)
        self.camera_display_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Label para mostrar la imagen de la cámara
        self.camera_label = ctk.CTkLabel(
            self.camera_display_frame,
            text="Cámara no iniciada",
            font=ctk.CTkFont(size=16)
        )
        self.camera_label.pack(expand=True)
        
        # Controles de cámara
        camera_controls = ctk.CTkFrame(camera_frame)
        camera_controls.pack(fill="x", padx=10, pady=10)
        
        self.start_camera_btn = ctk.CTkButton(
            camera_controls,
            text="Iniciar Cámara",
            command=self.start_camera,
            width=120
        )
        self.start_camera_btn.pack(side="left", padx=5)
        
        self.stop_camera_btn = ctk.CTkButton(
            camera_controls,
            text="Detener Cámara",
            command=self.stop_camera,
            width=120,
            state="disabled"
        )
        self.stop_camera_btn.pack(side="left", padx=5)
        
        # Indicador de estado
        self.status_label = ctk.CTkLabel(
            camera_frame,
            text="Estado: Cámara detenida",
            font=ctk.CTkFont(size=12)
        )
        self.status_label.pack(pady=5)
    
    def create_info_section(self, parent):
        """Crea la sección de información."""
        info_frame = ctk.CTkFrame(parent)
        info_frame.pack(side="right", fill="y", padx=(10, 0))
        
        # Título de información
        info_title = ctk.CTkLabel(
            info_frame,
            text="Información de Detección",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        info_title.pack(pady=10)
        
        # Controles de detección
        detection_controls = ctk.CTkFrame(info_frame)
        detection_controls.pack(fill="x", padx=20, pady=10)
        
        self.start_detection_btn = ctk.CTkButton(
            detection_controls,
            text="Iniciar Detección",
            command=self.start_detection,
            width=200,
            height=40,
            state="disabled"
        )
        self.start_detection_btn.pack(pady=10)
        
        self.stop_detection_btn = ctk.CTkButton(
            detection_controls,
            text="Detener Detección",
            command=self.stop_detection,
            width=200,
            height=40,
            state="disabled"
        )
        self.stop_detection_btn.pack(pady=10)
        
        # Información de personas detectadas
        detection_info = ctk.CTkFrame(info_frame)
        detection_info.pack(fill="both", expand=True, padx=20, pady=10)
        
        detection_info_title = ctk.CTkLabel(
            detection_info,
            text="Personas Detectadas",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        detection_info_title.pack(pady=10)
        
        # Lista de detecciones
        self.detections_listbox = ctk.CTkTextbox(
            detection_info,
            width=300,
            height=200
        )
        self.detections_listbox.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Estadísticas en tiempo real
        stats_frame = ctk.CTkFrame(info_frame)
        stats_frame.pack(fill="x", padx=20, pady=10)
        
        stats_title = ctk.CTkLabel(
            stats_frame,
            text="Estadísticas",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        stats_title.pack(pady=10)
        
        self.stats_label = ctk.CTkLabel(
            stats_frame,
            text="Detecciones: 0\nPersonas conocidas: 0\nPersonas desconocidas: 0",
            font=ctk.CTkFont(size=12),
            justify="left"
        )
        self.stats_label.pack(pady=10)
        
        # Información adicional
        info_text = ctk.CTkLabel(
            info_frame,
            text="Instrucciones:\n• Inicia la cámara primero\n• Luego activa la detección\n• Las personas conocidas aparecerán en verde\n• Las desconocidas en rojo\n• Las emociones se analizan automáticamente",
            font=ctk.CTkFont(size=12),
            justify="left"
        )
        info_text.pack(pady=20, padx=20)
    
    def start_camera(self):
        """Inicia la cámara."""
        try:
            # Detectar cámaras disponibles
            available_cameras = self.recognition_engine.get_available_cameras()
            
            if not available_cameras:
                messagebox.showerror("Error", "No se encontraron cámaras disponibles")
                return
            
            # Usar la primera cámara disponible
            camera_index = available_cameras[0]
            
            # Probar la cámara
            if not self.recognition_engine.test_camera(camera_index):
                messagebox.showerror("Error", f"No se pudo acceder a la cámara {camera_index}")
                return
            
            # Inicializar la cámara
            self.camera = cv2.VideoCapture(camera_index)
            self.camera_running = True
            
            # Actualizar interfaz
            self.start_camera_btn.configure(state="disabled")
            self.stop_camera_btn.configure(state="normal")
            self.start_detection_btn.configure(state="normal")
            self.status_label.configure(text="Estado: Cámara iniciada")
            
            # Iniciar hilo de captura
            self.detection_thread = threading.Thread(target=self.detection_loop, daemon=True)
            self.detection_thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al iniciar la cámara: {str(e)}")
    
    def stop_camera(self):
        """Detiene la cámara."""
        self.camera_running = False
        self.detection_enabled = False
        
        if self.camera:
            self.camera.release()
            self.camera = None
        
        # Actualizar interfaz
        self.start_camera_btn.configure(state="normal")
        self.stop_camera_btn.configure(state="disabled")
        self.start_detection_btn.configure(state="disabled")
        self.stop_detection_btn.configure(state="disabled")
        self.status_label.configure(text="Estado: Cámara detenida")
        self.camera_label.configure(text="Cámara detenida")
        
        # Limpiar información
        self.detections_listbox.delete("1.0", "end")
        self.current_detections = []
    
    def start_detection(self):
        """Inicia la detección."""
        if not self.camera_running:
            messagebox.showerror("Error", "Debe iniciar la cámara primero")
            return
        
        self.detection_enabled = True
        
        # Actualizar interfaz
        self.start_detection_btn.configure(state="disabled")
        self.stop_detection_btn.configure(state="normal")
        self.status_label.configure(text="Estado: Detección activa")
        
        # Limpiar información anterior
        self.detections_listbox.delete("1.0", "end")
        self.current_detections = []
    
    def stop_detection(self):
        """Detiene la detección."""
        self.detection_enabled = False
        
        # Actualizar interfaz
        self.start_detection_btn.configure(state="normal")
        self.stop_detection_btn.configure(state="disabled")
        self.status_label.configure(text="Estado: Cámara iniciada")
    
    def detection_loop(self):
        """Bucle principal de detección optimizado."""
        while self.camera_running and self.camera:
            try:
                ret, frame = self.camera.read()
                if not ret:
                    break
                
                # Procesar frame si la detección está habilitada
                if self.detection_enabled:
                    detections = self.recognition_engine.process_frame(frame)
                    self.current_detections = detections
                    
                    # Dibujar información en el frame
                    for detection in detections:
                        frame = self.recognition_engine.draw_face_info(frame, detection)
                    
                    # Actualizar información en la interfaz (solo cada cierto tiempo)
                    if hasattr(self, 'last_ui_update'):
                        if time.time() - self.last_ui_update > 0.5:  # Actualizar UI cada 0.5 segundos
                            self.update_detection_info()
                            self.last_ui_update = time.time()
                    else:
                        self.last_ui_update = time.time()
                        self.update_detection_info()
                else:
                    # Solo mostrar el frame sin procesar
                    pass
                
                # Actualizar visualización
                self.update_camera_display(frame)
                
                # Optimización: Reducir FPS para mejor rendimiento
                time.sleep(0.05)  # ~20 FPS en lugar de 30
                
            except Exception as e:
                print(f"Error en detección: {e}")
                break
    
    def update_camera_display(self, frame):
        """Actualiza la visualización de la cámara."""
        try:
            # Redimensionar frame para mostrar en la interfaz
            height, width = frame.shape[:2]
            max_width = 500
            max_height = 400
            
            if width > max_width or height > max_height:
                scale = min(max_width / width, max_height / height)
                new_width = int(width * scale)
                new_height = int(height * scale)
                frame = cv2.resize(frame, (new_width, new_height))
            
            # Convertir BGR a RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Convertir a PIL Image
            pil_image = Image.fromarray(rgb_frame)
            
            # Convertir a PhotoImage para Tkinter
            photo = ImageTk.PhotoImage(pil_image)
            
            # Actualizar el label
            self.camera_label.configure(image=photo, text="")
            self.camera_label.image = photo  # Mantener referencia
            
        except Exception as e:
            print(f"Error actualizando display: {e}")
    
    def update_detection_info(self):
        """Actualiza la información de detección."""
        try:
            # Limpiar información anterior
            self.detections_listbox.delete("1.0", "end")
            
            if not self.current_detections:
                self.detections_listbox.insert("1.0", "No se detectaron rostros")
                return
            
            # Mostrar información de cada detección
            info_text = ""
            known_count = 0
            unknown_count = 0
            
            for i, detection in enumerate(self.current_detections, 1):
                name = detection['name']
                emotion = detection['emotion']
                confidence = detection['emotion_confidence']
                distance = detection['recognition_distance']
                person_id = detection.get('person_id')
                
                if name == "Desconocido":
                    unknown_count += 1
                else:
                    known_count += 1
                
                info_text += f"Rostro {i}:\n"
                info_text += f"  Nombre: {name}\n"
                
                # Mostrar cédula si es una persona conocida
                if person_id and name != "Desconocido":
                    try:
                        person_info = self.recognition_engine.db_manager.get_person_by_id(person_id)
                        if person_info:
                            _, _, _, cedula, _, _ = person_info
                            info_text += f"  Cédula: {cedula}\n"
                    except:
                        pass
                
                info_text += f"  Emoción: {emotion}\n"
                info_text += f"  Precisión: {confidence:.1f}%\n"
                info_text += f"  Distancia: {distance:.3f}\n\n"
            
            self.detections_listbox.insert("1.0", info_text)
            
            # Actualizar estadísticas
            total_detections = len(self.current_detections)
            stats_text = f"Detecciones: {total_detections}\nPersonas conocidas: {known_count}\nPersonas desconocidas: {unknown_count}"
            self.stats_label.configure(text=stats_text)
            
        except Exception as e:
            print(f"Error actualizando información: {e}")
    
    def stop_detection(self):
        """Detiene la detección."""
        self.detection_enabled = False
        
        # Actualizar interfaz
        self.start_detection_btn.configure(state="normal")
        self.stop_detection_btn.configure(state="disabled")
        self.status_label.configure(text="Estado: Cámara iniciada")
    
    def cleanup(self):
        """Limpia recursos al cerrar el frame."""
        self.stop_camera()
