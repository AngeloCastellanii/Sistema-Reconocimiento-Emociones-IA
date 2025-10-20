"""
Frame de registro de nuevas personas en el sistema.
Permite capturar rostros y almacenar información personal.
"""

import customtkinter as ctk
from tkinter import messagebox, filedialog
import cv2
import threading
import time
from PIL import Image, ImageTk
import numpy as np


class RegistrationFrame(ctk.CTkFrame):
    """Frame para el registro de nuevas personas."""
    
    def __init__(self, parent, recognition_engine):
        """
        Inicializa el frame de registro.
        
        Args:
            parent: Widget padre
            recognition_engine: Instancia del motor de reconocimiento
        """
        super().__init__(parent)
        
        self.recognition_engine = recognition_engine
        self.camera = None
        self.camera_running = False
        self.capture_thread = None
        
        # Variables de control
        self.current_frame = None
        self.face_detected = False
        
        # Crear interfaz
        self.create_widgets()
        
        # Cargar lista de personas registradas
        self.refresh_persons_list()
    
    def create_widgets(self):
        """Crea los widgets de la interfaz."""
        # Título
        title_label = ctk.CTkLabel(
            self,
            text="Registro de Nueva Persona",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        title_label.pack(pady=20)
        
        # Frame principal con dos columnas
        main_content = ctk.CTkFrame(self)
        main_content.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Columna izquierda - Vista de cámara
        self.create_camera_section(main_content)
        
        # Columna derecha - Formulario de datos
        self.create_form_section(main_content)
    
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
    
    def create_form_section(self, parent):
        """Crea la sección del formulario."""
        form_frame = ctk.CTkFrame(parent)
        form_frame.pack(side="right", fill="y", padx=(10, 0))
        
        # Título del formulario
        form_title = ctk.CTkLabel(
            form_frame,
            text="Datos de la Persona",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        form_title.pack(pady=10)
        
        # Campos del formulario
        form_content = ctk.CTkFrame(form_frame)
        form_content.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Nombre
        nombre_label = ctk.CTkLabel(form_content, text="Nombre:")
        nombre_label.pack(anchor="w", pady=(10, 5))
        
        self.nombre_entry = ctk.CTkEntry(form_content, width=250)
        self.nombre_entry.pack(fill="x", pady=(0, 10))
        
        # Apellido
        apellido_label = ctk.CTkLabel(form_content, text="Apellido:")
        apellido_label.pack(anchor="w", pady=(10, 5))
        
        self.apellido_entry = ctk.CTkEntry(form_content, width=250)
        self.apellido_entry.pack(fill="x", pady=(0, 10))
        
        # Cédula de Identidad
        cedula_label = ctk.CTkLabel(form_content, text="Cédula de Identidad:")
        cedula_label.pack(anchor="w", pady=(10, 5))
        
        self.cedula_entry = ctk.CTkEntry(form_content, width=250, placeholder_text="Ej: 12345678")
        self.cedula_entry.pack(fill="x", pady=(0, 10))
        
        # Información adicional
        info_label = ctk.CTkLabel(
            form_content,
            text="Instrucciones:\n• Asegúrate de que solo aparezca una persona\n• Mantén buena iluminación\n• Mira directamente a la cámara\n• El rostro debe ser claramente visible",
            font=ctk.CTkFont(size=12),
            justify="left"
        )
        info_label.pack(pady=20)
        
        # Botones de acción
        action_frame = ctk.CTkFrame(form_frame)
        action_frame.pack(fill="x", padx=20, pady=10)
        
        self.register_btn = ctk.CTkButton(
            action_frame,
            text="Registrar Persona",
            command=self.register_person,
            width=200,
            height=40,
            state="disabled"
        )
        self.register_btn.pack(pady=10)
        
        self.clear_btn = ctk.CTkButton(
            action_frame,
            text="Limpiar Formulario",
            command=self.clear_form,
            width=200,
            height=30
        )
        self.clear_btn.pack(pady=5)
        
        # Sección de gestión de personas registradas
        management_frame = ctk.CTkFrame(form_frame)
        management_frame.pack(fill="x", padx=20, pady=10)

        management_title = ctk.CTkLabel(
            management_frame,
            text="Gestionar Personas Registradas",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        management_title.pack(pady=10)

        # Lista de personas registradas
        self.persons_listbox = ctk.CTkTextbox(
            management_frame,
            width=250,
            height=120
        )
        self.persons_listbox.pack(fill="x", padx=10, pady=5)

        # Barra de gestión con botones
        management_bar = ctk.CTkFrame(management_frame)
        management_bar.pack(fill="x", padx=10, pady=5)

        # Botón Actualizar
        self.refresh_btn = ctk.CTkButton(
            management_bar,
            text="Actualizar Lista",
            command=self.refresh_persons_list,
            width=80,
            height=30
        )
        self.refresh_btn.pack(side="left", padx=2)

        # Botón Modificar
        self.modify_btn = ctk.CTkButton(
            management_bar,
            text="Modificar",
            command=self.modify_selected_person,
            width=80,
            height=30,
            fg_color="#4ECDC4",
            hover_color="#45B7D1"
        )
        self.modify_btn.pack(side="left", padx=2)

        # Botón Eliminar
        self.delete_btn = ctk.CTkButton(
            management_bar,
            text="Eliminar",
            command=self.delete_selected_person,
            width=80,
            height=30,
            fg_color="#FF6B6B",
            hover_color="#FF5252"
        )
        self.delete_btn.pack(side="left", padx=2)
        
        # Progreso de registro
        self.progress_label = ctk.CTkLabel(
            form_frame,
            text="",
            font=ctk.CTkFont(size=12)
        )
        self.progress_label.pack(pady=5)
    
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
            self.status_label.configure(text="Estado: Cámara iniciada")
            
            # Iniciar hilo de captura
            self.capture_thread = threading.Thread(target=self.capture_loop, daemon=True)
            self.capture_thread.start()
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al iniciar la cámara: {str(e)}")
    
    def stop_camera(self):
        """Detiene la cámara."""
        self.camera_running = False
        
        if self.camera:
            self.camera.release()
            self.camera = None
        
        # Actualizar interfaz
        self.start_camera_btn.configure(state="normal")
        self.stop_camera_btn.configure(state="disabled")
        self.status_label.configure(text="Estado: Cámara detenida")
        self.camera_label.configure(text="Cámara detenida")
        self.register_btn.configure(state="disabled")
        self.face_detected = False
    
    def capture_loop(self):
        """Bucle principal de captura de video optimizado."""
        frame_counter = 0
        while self.camera_running and self.camera:
            try:
                ret, frame = self.camera.read()
                if not ret:
                    break
                
                frame_counter += 1
                
                # Optimización: Detectar rostros solo cada 3 frames
                if frame_counter % 3 == 0:
                    face_locations, face_encodings = self.recognition_engine.detect_faces_in_frame(frame)
                    
                    # Dibujar rectángulos alrededor de los rostros
                    for face_location in face_locations:
                        top, right, bottom, left = face_location
                        cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                    
                    # Actualizar estado de detección de rostro
                    self.face_detected = len(face_locations) == 1
                    
                    # Actualizar botón solo cuando cambie el estado
                    self.update_registration_button()
                
                # Actualizar interfaz
                self.update_camera_display(frame)
                
                # Optimización: Reducir FPS para mejor rendimiento
                time.sleep(0.05)  # ~20 FPS
                
            except Exception as e:
                print(f"Error en captura: {e}")
                break
    
    def update_camera_display(self, frame):
        """Actualiza la visualización de la cámara."""
        try:
            # Redimensionar frame para mostrar en la interfaz
            height, width = frame.shape[:2]
            max_width = 400
            max_height = 300
            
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
    
    def update_registration_button(self):
        """Actualiza el estado del botón de registro."""
        if self.face_detected and self.is_form_valid():
            self.register_btn.configure(state="normal")
        else:
            self.register_btn.configure(state="disabled")
    
    def is_form_valid(self):
        """Verifica si el formulario está completo y válido."""
        nombre = self.nombre_entry.get().strip()
        apellido = self.apellido_entry.get().strip()
        cedula = self.cedula_entry.get().strip()
        
        # Cédula es obligatoria y debe tener al menos 6 dígitos
        cedula_valid = cedula and len(cedula) >= 6 and cedula.isdigit()
        
        return nombre and apellido and cedula_valid
    
    def register_person(self):
        """Registra una nueva persona."""
        if not self.camera_running or not self.face_detected:
            messagebox.showerror("Error", "Debe iniciar la cámara y detectar un rostro")
            return
        
        # Obtener datos del formulario
        nombre = self.nombre_entry.get().strip()
        apellido = self.apellido_entry.get().strip()
        cedula = self.cedula_entry.get().strip()
        
        # Validar datos
        if not nombre or not apellido:
            messagebox.showerror("Error", "Nombre y apellido son obligatorios")
            return
        
        if not cedula or len(cedula) < 6 or not cedula.isdigit():
            messagebox.showerror("Error", "Cédula debe tener al menos 6 dígitos")
            return
        
        # Mostrar progreso
        self.progress_label.configure(text="Registrando persona...")
        self.register_btn.configure(state="disabled")
        
        # Registrar en un hilo separado para no bloquear la UI
        def register_thread():
            try:
                # Capturar frame actual
                ret, frame = self.camera.read()
                if ret:
                    success, message = self.recognition_engine.register_new_face(
                        frame, nombre, apellido, cedula
                    )
                    
                    # Actualizar UI en el hilo principal
                    self.after(0, lambda: self.handle_registration_result(success, message))
                else:
                    self.after(0, lambda: self.handle_registration_result(False, "Error al capturar imagen"))
                    
            except Exception as e:
                self.after(0, lambda: self.handle_registration_result(False, f"Error: {str(e)}"))
        
        threading.Thread(target=register_thread, daemon=True).start()
    
    def handle_registration_result(self, success, message):
        """Maneja el resultado del registro."""
        self.progress_label.configure(text="")
        self.register_btn.configure(state="normal")
        
        if success:
            messagebox.showinfo("Éxito", message)
            self.clear_form()
            # Actualizar la lista de personas registradas
            self.refresh_persons_list()
        else:
            messagebox.showerror("Error", message)
    
    def clear_form(self):
        """Limpia el formulario."""
        self.nombre_entry.delete(0, "end")
        self.apellido_entry.delete(0, "end")
        self.cedula_entry.delete(0, "end")
        self.progress_label.configure(text="")
    
    def refresh_persons_list(self):
        """Actualiza la lista de personas registradas."""
        try:
            # Obtener todas las personas de la base de datos
            persons = self.recognition_engine.db_manager.get_all_persons()
            
            # Limpiar la lista
            self.persons_listbox.delete("1.0", "end")
            
            if persons:
                persons_text = "Personas registradas:\n\n"
                for person_id, nombre, apellido, cedula, _, fecha_registro in persons:
                    persons_text += f"ID: {person_id}\n"
                    persons_text += f"Nombre: {nombre} {apellido}\n"
                    persons_text += f"Cédula: {cedula}\n"
                    persons_text += f"Registrado: {fecha_registro[:10]}\n"
                    persons_text += "-" * 30 + "\n"

                self.persons_listbox.insert("1.0", persons_text)
            else:
                self.persons_listbox.insert("1.0", "No hay personas registradas")
                
        except Exception as e:
            messagebox.showerror("Error", f"Error al cargar la lista: {str(e)}")
    
    def modify_selected_person(self):
        """Modifica los datos de la persona seleccionada."""
        try:
            # Obtener el texto seleccionado
            selected_text = self.persons_listbox.get("sel.first", "sel.last")

            if not selected_text:
                messagebox.showwarning("Advertencia", "Selecciona una persona de la lista")
                return

            # Extraer el ID de la persona seleccionada
            lines = selected_text.split('\n')
            person_id = None

            for line in lines:
                if line.startswith("ID:"):
                    person_id = int(line.split(":")[1].strip())
                    break

            if person_id is None:
                messagebox.showerror("Error", "No se pudo identificar la persona seleccionada")
                return

            # Obtener información de la persona
            person_info = self.recognition_engine.db_manager.get_person_by_id(person_id)

            if not person_info:
                messagebox.showerror("Error", "La persona no existe")
                return

            _, nombre_actual, apellido_actual, cedula_actual, _, _ = person_info

            # Crear ventana de modificación
            self.create_modify_window(person_id, nombre_actual, apellido_actual, cedula_actual)

        except Exception as e:
            messagebox.showerror("Error", f"Error al modificar persona: {str(e)}")

    def create_modify_window(self, person_id, nombre_actual, apellido_actual, cedula_actual):
        """Crea una ventana para modificar los datos de una persona."""
        modify_window = ctk.CTkToplevel(self)
        modify_window.title("Modificar Persona")
        modify_window.geometry("400x300")
        modify_window.resizable(False, False)
        
        # Centrar la ventana
        modify_window.transient(self)
        modify_window.grab_set()

        # Título
        title_label = ctk.CTkLabel(
            modify_window,
            text=f"Modificar: {nombre_actual} {apellido_actual}",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        title_label.pack(pady=20)

        # Frame principal
        main_frame = ctk.CTkFrame(modify_window)
        main_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Campos del formulario
        ctk.CTkLabel(main_frame, text="Nombre:").pack(anchor="w", pady=(10, 5))
        nombre_entry = ctk.CTkEntry(main_frame, width=300)
        nombre_entry.pack(fill="x", pady=(0, 10))
        nombre_entry.insert(0, nombre_actual)

        ctk.CTkLabel(main_frame, text="Apellido:").pack(anchor="w", pady=(10, 5))
        apellido_entry = ctk.CTkEntry(main_frame, width=300)
        apellido_entry.pack(fill="x", pady=(0, 10))
        apellido_entry.insert(0, apellido_actual)

        ctk.CTkLabel(main_frame, text="Cédula:").pack(anchor="w", pady=(10, 5))
        cedula_entry = ctk.CTkEntry(main_frame, width=300)
        cedula_entry.pack(fill="x", pady=(0, 10))
        cedula_entry.insert(0, cedula_actual)

        # Botones
        buttons_frame = ctk.CTkFrame(main_frame)
        buttons_frame.pack(fill="x", pady=20)

        def save_changes():
            nuevo_nombre = nombre_entry.get().strip()
            nuevo_apellido = apellido_entry.get().strip()
            nueva_cedula = cedula_entry.get().strip()

            # Validar datos
            if not nuevo_nombre or not nuevo_apellido:
                messagebox.showerror("Error", "Nombre y apellido son obligatorios")
                return

            if not nueva_cedula or len(nueva_cedula) < 6 or not nueva_cedula.isdigit():
                messagebox.showerror("Error", "Cédula debe tener al menos 6 dígitos")
                return

            # Actualizar en base de datos
            success = self.recognition_engine.db_manager.update_person(
                person_id, nuevo_nombre, nuevo_apellido, nueva_cedula
            )

            if success:
                messagebox.showinfo("Éxito", "Persona actualizada exitosamente")
                modify_window.destroy()
                # Actualizar la lista
                self.refresh_persons_list()
            else:
                messagebox.showerror("Error", "La cédula ya está registrada por otra persona")

        def cancel_changes():
            modify_window.destroy()

        ctk.CTkButton(
            buttons_frame,
            text="Guardar Cambios",
            command=save_changes,
            width=150,
            height=35,
            fg_color="#4ECDC4",
            hover_color="#45B7D1"
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            buttons_frame,
            text="Cancelar",
            command=cancel_changes,
            width=150,
            height=35
        ).pack(side="right", padx=5)

    def delete_selected_person(self):
        """Elimina la persona seleccionada."""
        try:
            # Obtener el texto seleccionado
            selected_text = self.persons_listbox.get("sel.first", "sel.last")
            
            if not selected_text:
                messagebox.showwarning("Advertencia", "Selecciona una persona de la lista")
                return
            
            # Extraer el ID de la persona seleccionada
            lines = selected_text.split('\n')
            person_id = None
            
            for line in lines:
                if line.startswith("ID:"):
                    person_id = int(line.split(":")[1].strip())
                    break
            
            if person_id is None:
                messagebox.showerror("Error", "No se pudo identificar la persona seleccionada")
                return
            
            # Obtener información de la persona para confirmación
            person_info = self.recognition_engine.db_manager.get_person_by_id(person_id)
            
            if not person_info:
                messagebox.showerror("Error", "La persona no existe")
                return
            
            _, nombre, apellido, cedula, _, _ = person_info

            # Confirmar eliminación
            confirm = messagebox.askyesno(
                "Confirmar Eliminación",
                f"¿Estás seguro de que quieres eliminar a {nombre} {apellido}?\n"
                f"Cédula: {cedula}\n\n"
                f"Esto también eliminará TODOS sus registros de detecciones.\n"
                f"Esta acción NO se puede deshacer.",
                icon="warning"
            )
            
            if confirm:
                # Eliminar la persona y sus detecciones
                success = self.recognition_engine.db_manager.delete_person(person_id)
                
                if success:
                    messagebox.showinfo("Éxito", f"{nombre} {apellido} ha sido eliminado exitosamente")
                    
                    # Recargar rostros conocidos en el motor de reconocimiento
                    self.recognition_engine.load_known_faces()
                    
                    # Actualizar la lista
                    self.refresh_persons_list()
                else:
                    messagebox.showerror("Error", "No se pudo eliminar la persona")
                    
        except Exception as e:
            messagebox.showerror("Error", f"Error al eliminar persona: {str(e)}")
    
    def cleanup(self):
        """Limpia recursos al cerrar el frame."""
        self.stop_camera()
