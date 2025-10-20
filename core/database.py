"""
Módulo de base de datos para el sistema de reconocimiento facial.
Maneja la conexión, creación de tablas y operaciones CRUD.
"""

import sqlite3
import pickle
import os
from datetime import datetime
from typing import List, Tuple, Optional, Dict, Any


class DatabaseManager:
    """Gestor de base de datos SQLite para el sistema de reconocimiento facial."""
    
    def __init__(self, db_path: str = "facial_recognition.db"):
        """
        Inicializa el gestor de base de datos.
        
        Args:
            db_path: Ruta del archivo de base de datos SQLite
        """
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Inicializa la base de datos y crea las tablas necesarias."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Crear tabla de personas
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS personas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL,
                    apellido TEXT NOT NULL,
                    cedula TEXT UNIQUE NOT NULL,
                    embedding BLOB NOT NULL,
                    fecha_registro TEXT NOT NULL
                )
            """)
            
            # Crear tabla de detecciones
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS detecciones (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    persona_id INTEGER,
                    emocion TEXT NOT NULL,
                    confianza REAL NOT NULL,
                    timestamp TEXT NOT NULL,
                    FOREIGN KEY (persona_id) REFERENCES personas (id)
                )
            """)
            
            conn.commit()
    
    def add_person(self, nombre: str, apellido: str, cedula: str, embedding: List[float]) -> bool:
        """
        Añade una nueva persona a la base de datos.
        
        Args:
            nombre: Nombre de la persona
            apellido: Apellido de la persona
            cedula: Cédula única de la persona
            embedding: Vector de características faciales
            
        Returns:
            True si se añadió correctamente, False si la cédula ya existe
        """
        try:
            # Serializar el embedding usando pickle
            embedding_blob = pickle.dumps(embedding)
            fecha_registro = datetime.now().isoformat()
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO personas (nombre, apellido, cedula, embedding, fecha_registro)
                    VALUES (?, ?, ?, ?, ?)
                """, (nombre, apellido, cedula, embedding_blob, fecha_registro))
                conn.commit()
                return True
                
        except sqlite3.IntegrityError:
            # Cédula duplicada
            return False
        except Exception as e:
            print(f"Error al añadir persona: {e}")
            return False
    
    def get_all_persons(self) -> List[Tuple[int, str, str, str, List[float], str]]:
        """
        Obtiene todas las personas registradas.
        
        Returns:
            Lista de tuplas con (id, nombre, apellido, cedula, embedding, fecha_registro)
        """
        persons = []
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT id, nombre, apellido, cedula, embedding, fecha_registro FROM personas")
            
            for row in cursor.fetchall():
                # Deserializar el embedding
                embedding = pickle.loads(row[4])
                persons.append((row[0], row[1], row[2], row[3], embedding, row[5]))
        
        return persons
    
    def get_person_by_id(self, person_id: int) -> Optional[Tuple[int, str, str, str, List[float], str]]:
        """
        Obtiene una persona por su ID.
        
        Args:
            person_id: ID de la persona
            
        Returns:
            Tupla con los datos de la persona o None si no existe
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, nombre, apellido, cedula, embedding, fecha_registro 
                FROM personas WHERE id = ?
            """, (person_id,))
            
            row = cursor.fetchone()
            if row:
                embedding = pickle.loads(row[4])
                return (row[0], row[1], row[2], row[3], embedding, row[5])
        
        return None
    
    def add_detection(self, persona_id: Optional[int], emocion: str, confianza: float) -> bool:
        """
        Añade una nueva detección a la base de datos.
        
        Args:
            persona_id: ID de la persona detectada (None si es desconocida)
            emocion: Emoción detectada
            confianza: Nivel de confianza de la predicción
            
        Returns:
            True si se añadió correctamente
        """
        try:
            timestamp = datetime.now().isoformat()
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO detecciones (persona_id, emocion, confianza, timestamp)
                    VALUES (?, ?, ?, ?)
                """, (persona_id, emocion, confianza, timestamp))
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Error al añadir detección: {e}")
            return False
    
    def get_detections_by_person(self, persona_id: int) -> List[Tuple[int, str, float, str]]:
        """
        Obtiene todas las detecciones de una persona específica.
        
        Args:
            persona_id: ID de la persona
            
        Returns:
            Lista de tuplas con (id, emocion, confianza, timestamp)
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, emocion, confianza, timestamp 
                FROM detecciones 
                WHERE persona_id = ?
                ORDER BY timestamp DESC
            """, (persona_id,))
            
            return cursor.fetchall()
    
    def get_all_detections(self) -> List[Tuple[int, Optional[int], str, float, str]]:
        """
        Obtiene todas las detecciones registradas.
        
        Returns:
            Lista de tuplas con (id, persona_id, emocion, confianza, timestamp)
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, persona_id, emocion, confianza, timestamp 
                FROM detecciones 
                ORDER BY timestamp DESC
            """)
            
            return cursor.fetchall()
    
    def get_emotion_stats_by_person(self, persona_id: int) -> Dict[str, int]:
        """
        Obtiene estadísticas de emociones para una persona específica.
        
        Args:
            persona_id: ID de la persona
            
        Returns:
            Diccionario con emociones como clave y cantidad como valor
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT emocion, COUNT(*) 
                FROM detecciones 
                WHERE persona_id = ?
                GROUP BY emocion
            """, (persona_id,))
            
            return dict(cursor.fetchall())
    
    def get_general_stats(self) -> Dict[str, Any]:
        """
        Obtiene estadísticas generales del sistema.
        
        Returns:
            Diccionario con estadísticas generales
        """
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Total de personas registradas
            cursor.execute("SELECT COUNT(*) FROM personas")
            total_personas = cursor.fetchone()[0]
            
            # Total de detecciones
            cursor.execute("SELECT COUNT(*) FROM detecciones")
            total_detecciones = cursor.fetchone()[0]
            
            # Emoción más detectada
            cursor.execute("""
                SELECT emocion, COUNT(*) 
                FROM detecciones 
                GROUP BY emocion 
                ORDER BY COUNT(*) DESC 
                LIMIT 1
            """)
            emocion_mas_detectada = cursor.fetchone()
            
            # Estadísticas por emoción
            cursor.execute("""
                SELECT emocion, COUNT(*) 
                FROM detecciones 
                GROUP BY emocion
            """)
            emociones_stats = dict(cursor.fetchall())
            
            return {
                'total_personas': total_personas,
                'total_detecciones': total_detecciones,
                'emocion_mas_detectada': emocion_mas_detectada[0] if emocion_mas_detectada else None,
                'emociones_stats': emociones_stats
            }
    
    def update_person(self, person_id: int, nombre: str, apellido: str, cedula: str) -> bool:
        """
        Actualiza los datos de una persona existente.
        
        Args:
            person_id: ID de la persona a actualizar
            nombre: Nuevo nombre
            apellido: Nuevo apellido
            cedula: Nueva cédula
            
        Returns:
            True si se actualizó correctamente, False si la cédula ya existe
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    UPDATE personas 
                    SET nombre = ?, apellido = ?, cedula = ?
                    WHERE id = ?
                """, (nombre, apellido, cedula, person_id))
                conn.commit()
                return True
                
        except sqlite3.IntegrityError:
            # Cédula duplicada
            return False
        except Exception as e:
            print(f"Error al actualizar persona: {e}")
            return False
    
    def delete_person(self, person_id: int) -> bool:
        """
        Elimina una persona y todas sus detecciones.
        
        Args:
            person_id: ID de la persona a eliminar
            
        Returns:
            True si se eliminó correctamente
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Eliminar detecciones de la persona
                cursor.execute("DELETE FROM detecciones WHERE persona_id = ?", (person_id,))
                
                # Eliminar la persona
                cursor.execute("DELETE FROM personas WHERE id = ?", (person_id,))
                
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Error al eliminar persona: {e}")
            return False
    
    def clear_all_data(self) -> bool:
        """
        Elimina todos los datos de la base de datos.
        
        Returns:
            True si se eliminó correctamente
        """
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Eliminar todas las detecciones
                cursor.execute("DELETE FROM detecciones")
                
                # Eliminar todas las personas
                cursor.execute("DELETE FROM personas")
                
                # Reiniciar los contadores de ID
                cursor.execute("DELETE FROM sqlite_sequence WHERE name='personas'")
                cursor.execute("DELETE FROM sqlite_sequence WHERE name='detecciones'")
                
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Error al limpiar base de datos: {e}")
            return False
    
    def export_detections_to_csv(self, file_path: str) -> bool:
        """
        Exporta todas las detecciones a un archivo CSV.
        
        Args:
            file_path: Ruta del archivo CSV a crear
            
        Returns:
            True si se exportó correctamente
        """
        try:
            import pandas as pd
            
            with sqlite3.connect(self.db_path) as conn:
                # Consulta que incluye el nombre y cédula de la persona
                query = """
                    SELECT 
                        d.id,
                        COALESCE(p.nombre || ' ' || p.apellido, 'Desconocido') as persona,
                        COALESCE(p.cedula, 'N/A') as cedula,
                        d.emocion,
                        d.confianza,
                        d.timestamp
                    FROM detecciones d
                    LEFT JOIN personas p ON d.persona_id = p.id
                    ORDER BY d.timestamp DESC
                """
                
                df = pd.read_sql_query(query, conn)
                df.to_csv(file_path, index=False)
                return True
                
        except Exception as e:
            print(f"Error al exportar CSV: {e}")
            return False
