"""
Módulo de reconocimiento facial y análisis de emociones.
Maneja la detección, reconocimiento y análisis emocional de rostros.
"""

import cv2
import numpy as np
import face_recognition
from deepface import DeepFace
from typing import List, Tuple, Optional, Dict, Any
import threading
import time


class FacialRecognitionEngine:
    """Motor de reconocimiento facial y análisis de emociones."""
    
    def __init__(self, db_manager):
        """
        Inicializa el motor de reconocimiento facial.
        
        Args:
            db_manager: Instancia del gestor de base de datos
        """
        self.db_manager = db_manager
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_ids = []
        self.face_tolerance = 0.6  # Umbral de similitud para reconocimiento
        self.load_known_faces()
        
        # Configuración de DeepFace para análisis de emociones
        self.emotion_models = ['emotion']
        self.emotion_backends = ['opencv']
        
        # Diccionario de traducción de emociones
        self.emotion_translation = {
            'angry': 'Enojado',
            'disgust': 'Disgusto', 
            'fear': 'Miedo',
            'happy': 'Felicidad',
            'sad': 'Tristeza',
            'surprise': 'Sorpresa',
            'neutral': 'Neutral'
        }
        
        # Variables para optimización de rendimiento
        self.frame_skip_counter = 0
        self.frame_skip_interval = 3  # Procesar cada 3 frames para mejor rendimiento
        self.last_emotion_analysis = {}  # Cache para análisis de emociones
    
    def load_known_faces(self):
        """Carga todos los rostros conocidos desde la base de datos."""
        self.known_face_encodings = []
        self.known_face_names = []
        self.known_face_ids = []
        
        persons = self.db_manager.get_all_persons()
        for person_id, nombre, apellido, email, embedding, fecha_registro in persons:
            self.known_face_encodings.append(np.array(embedding))
            self.known_face_names.append(f"{nombre} {apellido}")
            self.known_face_ids.append(person_id)
    
    def detect_faces_in_frame(self, frame: np.ndarray) -> Tuple[List[Tuple], List[np.ndarray]]:
        """
        Detecta rostros en un frame de video.
        
        Args:
            frame: Frame de video en formato BGR
            
        Returns:
            Tupla con (ubicaciones_de_rostros, encodings_de_rostros)
        """
        # Convertir BGR a RGB para face_recognition
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Encontrar ubicaciones de rostros
        face_locations = face_recognition.face_locations(rgb_frame)
        
        # Calcular encodings de los rostros encontrados
        face_encodings = face_recognition.face_encodings(rgb_frame, face_locations)
        
        return face_locations, face_encodings
    
    def recognize_face(self, face_encoding: np.ndarray) -> Tuple[Optional[str], Optional[int], float]:
        """
        Reconoce un rostro comparándolo con los rostros conocidos.
        
        Args:
            face_encoding: Encoding del rostro a reconocer
            
        Returns:
            Tupla con (nombre, id_persona, distancia)
        """
        if len(self.known_face_encodings) == 0:
            return None, None, 1.0
        
        # Comparar con rostros conocidos
        face_distances = face_recognition.face_distance(self.known_face_encodings, face_encoding)
        
        # Encontrar la mejor coincidencia
        best_match_index = np.argmin(face_distances)
        
        if face_distances[best_match_index] <= self.face_tolerance:
            return (self.known_face_names[best_match_index], 
                   self.known_face_ids[best_match_index], 
                   face_distances[best_match_index])
        else:
            return None, None, face_distances[best_match_index]
    
    def analyze_emotion(self, face_image: np.ndarray) -> Tuple[str, float]:
        """
        Analiza la emoción de un rostro.
        
        Args:
            face_image: Imagen del rostro en formato BGR
            
        Returns:
            Tupla con (emoción_en_español, confianza_como_porcentaje)
        """
        try:
            # Convertir BGR a RGB para DeepFace
            rgb_face = cv2.cvtColor(face_image, cv2.COLOR_BGR2RGB)
            
            # Analizar emoción usando DeepFace
            result = DeepFace.analyze(
                rgb_face, 
                actions=self.emotion_models,
                enforce_detection=False,
                detector_backend=self.emotion_backends[0]
            )
            
            # Extraer la emoción dominante
            if isinstance(result, list):
                result = result[0]
            
            emotions = result['emotion']
            dominant_emotion = max(emotions, key=emotions.get)
            confidence_percentage = emotions[dominant_emotion]  # Ya está en porcentaje
            
            # Traducir emoción al español
            emotion_spanish = self.emotion_translation.get(dominant_emotion, dominant_emotion)
            
            return emotion_spanish, confidence_percentage
            
        except Exception as e:
            print(f"Error en análisis de emoción: {e}")
            return "Neutral", 50.0
    
    def process_frame(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """
        Procesa un frame completo: detecta rostros, los reconoce y analiza emociones.
        Optimizado para mejor rendimiento.
        
        Args:
            frame: Frame de video en formato BGR
            
        Returns:
            Lista de diccionarios con información de cada rostro detectado
        """
        results = []
        
        # Optimización: Saltar algunos frames para mejorar rendimiento
        self.frame_skip_counter += 1
        if self.frame_skip_counter % self.frame_skip_interval != 0:
            return results  # Retornar lista vacía para frames saltados
        
        # Detectar rostros
        face_locations, face_encodings = self.detect_faces_in_frame(frame)
        
        for i, (face_location, face_encoding) in enumerate(zip(face_locations, face_encodings)):
            # Reconocer rostro
            name, person_id, distance = self.recognize_face(face_encoding)
            
            # Extraer región del rostro para análisis de emoción
            top, right, bottom, left = face_location
            face_image = frame[top:bottom, left:right]
            
            # Optimización: Cache para análisis de emociones
            face_key = f"{left}_{top}_{right}_{bottom}"
            if face_key in self.last_emotion_analysis:
                emotion, confidence = self.last_emotion_analysis[face_key]
            else:
                # Analizar emoción solo si no está en cache
                emotion, confidence = self.analyze_emotion(face_image)
                self.last_emotion_analysis[face_key] = (emotion, confidence)
                
                # Limpiar cache si tiene muchos elementos
                if len(self.last_emotion_analysis) > 10:
                    self.last_emotion_analysis.clear()
            
            # Guardar detección en base de datos (solo cada cierto tiempo para no sobrecargar)
            if self.frame_skip_counter % (self.frame_skip_interval * 5) == 0:
                self.db_manager.add_detection(person_id, emotion, confidence / 100.0)
            
            # Preparar resultado
            result = {
                'face_location': face_location,
                'name': name if name else "Desconocido",
                'person_id': person_id,
                'emotion': emotion,
                'emotion_confidence': confidence,  # Ya está en porcentaje
                'recognition_distance': distance
            }
            
            results.append(result)
        
        return results
    
    def register_new_face(self, frame: np.ndarray, nombre: str, apellido: str, cedula: str, 
                         num_samples: int = 5) -> Tuple[bool, str]:
        """
        Registra un nuevo rostro capturando múltiples muestras.
        
        Args:
            frame: Frame de video actual
            nombre: Nombre de la persona
            apellido: Apellido de la persona
            cedula: Cédula de la persona
            num_samples: Número de muestras a capturar
            
        Returns:
            Tupla con (éxito, mensaje)
        """
        try:
            # Detectar rostros en el frame
            face_locations, face_encodings = self.detect_faces_in_frame(frame)
            
            if len(face_encodings) == 0:
                return False, "No se detectó ningún rostro en la imagen"
            
            if len(face_encodings) > 1:
                return False, "Se detectaron múltiples rostros. Por favor, asegúrate de que solo aparezca una persona"
            
            # Verificar calidad del rostro (tamaño mínimo)
            top, right, bottom, left = face_locations[0]
            face_width = right - left
            face_height = bottom - top
            
            if face_width < 100 or face_height < 100:
                return False, "El rostro es demasiado pequeño. Acércate más a la cámara"
            
            # Capturar múltiples muestras del mismo rostro
            samples = []
            for _ in range(num_samples):
                # Simular captura de muestras (en una implementación real, 
                # esto se haría con múltiples frames)
                samples.append(face_encodings[0])
                time.sleep(0.1)  # Pequeña pausa entre muestras
            
            # Calcular embedding promedio
            avg_encoding = np.mean(samples, axis=0)
            
            # Guardar en base de datos
            success = self.db_manager.add_person(nombre, apellido, cedula, avg_encoding.tolist())
            
            if success:
                # Recargar rostros conocidos
                self.load_known_faces()
                return True, f"Persona {nombre} {apellido} registrada exitosamente"
            else:
                return False, "La cédula ya está registrada en el sistema"
                
        except Exception as e:
            return False, f"Error durante el registro: {str(e)}"
    
    def draw_face_info(self, frame: np.ndarray, face_info: Dict[str, Any]) -> np.ndarray:
        """
        Dibuja información del rostro en el frame.
        
        Args:
            frame: Frame de video
            face_info: Información del rostro detectado
            
        Returns:
            Frame con información dibujada
        """
        top, right, bottom, left = face_info['face_location']
        
        # Color del rectángulo según si es conocido o no
        color = (0, 255, 0) if face_info['name'] != "Desconocido" else (0, 0, 255)
        
        # Dibujar rectángulo alrededor del rostro
        cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
        
        # Preparar texto a mostrar
        name_text = face_info['name']
        emotion_text = f"{face_info['emotion']} ({face_info['emotion_confidence']:.1f}%)"
        
        # Obtener cédula si es una persona conocida
        cedula_text = ""
        if face_info['name'] != "Desconocido" and face_info.get('person_id'):
            try:
                person_info = self.db_manager.get_person_by_id(face_info['person_id'])
                if person_info:
                    _, _, _, cedula, _, _ = person_info
                    cedula_text = f"CI: {cedula}"
            except:
                pass
        
        # Dibujar fondo para el texto (más alto si hay cédula)
        text_height = 80 if cedula_text else 60
        cv2.rectangle(frame, (left, bottom - text_height), (right, bottom), color, -1)
        
        # Dibujar texto
        y_offset = bottom - 10
        cv2.putText(frame, name_text, (left + 6, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        if cedula_text:
            y_offset -= 25
            cv2.putText(frame, cedula_text, (left + 6, y_offset), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        y_offset -= 25
        cv2.putText(frame, emotion_text, (left + 6, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        return frame
    
    def get_available_cameras(self) -> List[int]:
        """
        Detecta cámaras disponibles en el sistema.
        
        Returns:
            Lista de índices de cámaras disponibles
        """
        available_cameras = []
        
        for i in range(10):  # Probar hasta 10 cámaras
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available_cameras.append(i)
                cap.release()
        
        return available_cameras
    
    def test_camera(self, camera_index: int) -> bool:
        """
        Prueba si una cámara está funcionando correctamente.
        
        Args:
            camera_index: Índice de la cámara a probar
            
        Returns:
            True si la cámara funciona correctamente
        """
        try:
            cap = cv2.VideoCapture(camera_index)
            if not cap.isOpened():
                return False
            
            ret, frame = cap.read()
            cap.release()
            
            return ret and frame is not None
            
        except Exception:
            return False
