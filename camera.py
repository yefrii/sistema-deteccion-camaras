"""
=============================================================================
GESTIÓN DE CÁMARAS OPTIMIZADA CON THREADING
=============================================================================
Archivo: camera.py
Descripción: Gestión de streams de video con threading y auto-reconexión
"""

import cv2
import time
import threading
import os
from datetime import datetime
from config import (
    MAX_RECONNECT_ATTEMPTS,
    RECONNECT_DELAY,
    RECORDINGS_DIR,
    VIDEO_CODEC,
    VIDEO_FPS,
    RECORDING_DURATION
)

class CameraStream:
    """
    Stream de cámara individual con threading y auto-reconexión
    
    Características:
    - Captura en thread separado
    - Auto-reconexión si se pierde conexión
    - Grabación thread-safe
    - Estadísticas en tiempo real
    """
    
    def __init__(self, config, index):
        """
        Inicializa el stream de cámara
        
        Args:
            config: Diccionario con configuración de la cámara
            index: Índice único de la cámara
        """
        self.index = index
        self.name = config['name']
        self.location = config['location']
        
        # Convertir source a tipo correcto
        source = config['source']
        if isinstance(source, str) and source.isdigit():
            self.source = int(source)  # Convertir "0" → 0
        else:
            self.source = source
        
        self.signal_type = config['signal']
        self.cam_type = config['type']
        
        # Estado de la cámara
        self.cap = None
        self.is_active = False
        self.current_frame = None
        self.processed_frame = None
        
        # Batería simulada (solo para celulares)
        self.battery = 100 if self.signal_type in ["5G", "4G"] else None
        self.signal_strength = -45
        
        # Estados de detección
        self.fall_detected = False
        self.person_detected = False
        
        # Threading
        self.lock = threading.Lock()
        self.capture_thread = None
        
        # Estadísticas
        self.fps = 0
        self.frame_count = 0
        self.process_count = 0
        self.start_time = time.time()
        self.last_frame_time = time.time()
        
        # Grabación
        self.recording = False
        self.video_writer = None
        self.recording_lock = threading.Lock()
        self.recording_stop_timer = None
        
    def start(self):
        """
        Inicia la cámara y el thread de captura
        
        Returns:
            bool: True si se inició correctamente
        """
        try:
            self.cap = cv2.VideoCapture(self.source)
            
            if self.cap.isOpened():
                # OPTIMIZACIONES EXTREMAS para reducir latencia
                if isinstance(self.source, str) and 'http' in self.source:
                    self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Buffer mínimo
                    self.cap.set(cv2.CAP_PROP_FPS, 30)
                else:
                    # Para cámaras locales (laptop)
                    self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                    self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                    self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                    self.cap.set(cv2.CAP_PROP_FPS, 30)
                
                self.is_active = True
                self.start_time = time.time()
                
                # Iniciar thread de captura
                self.capture_thread = threading.Thread(
                    target=self._capture_loop,
                    daemon=True,
                    name=f"Camera-{self.name}"
                )
                self.capture_thread.start()
                
                return True
            else:
                print(f"❌ No se pudo abrir {self.name}")
                return False
                
        except Exception as e:
            print(f"❌ Error iniciando {self.name}: {e}")
            return False
    
    def _capture_loop(self):
        """
        Loop principal de captura de frames (corre en thread separado)
        """
        reconnect_attempts = 0
        
        while self.is_active:
            try:
                ret, frame = self.cap.read()
                
                if ret and frame is not None:
                    # Reset contador de reconexión
                    reconnect_attempts = 0
                    
                    with self.lock:
                        self.current_frame = frame.copy()
                        self.frame_count += 1
                        
                        # Calcular FPS
                        current_time = time.time()
                        elapsed = current_time - self.last_frame_time
                        if elapsed > 0:
                            self.fps = 1 / elapsed
                        self.last_frame_time = current_time
                        
                        # Simular descarga de batería
                        if self.battery is not None:
                            self.battery = max(20, self.battery - 0.0005)
                        
                        # Grabar frame si está activo
                        if self.recording and self.video_writer:
                            try:
                                self.video_writer.write(frame)
                            except Exception as e:
                                print(f"⚠️ Error grabando frame: {e}")
                else:
                    # No se pudo leer frame - intentar reconectar
                    self._handle_reconnection(reconnect_attempts)
                    reconnect_attempts += 1
                    
            except Exception as e:
                print(f"⚠️ Error en captura {self.name}: {e}")
                time.sleep(1)
    
    def _handle_reconnection(self, attempt):
        """
        Maneja la reconexión automática
        
        Args:
            attempt: Número de intento actual
        """
        if attempt < MAX_RECONNECT_ATTEMPTS:
            print(f"⚠️ Reconectando {self.name}... ({attempt+1}/{MAX_RECONNECT_ATTEMPTS})")
            time.sleep(RECONNECT_DELAY)
            
            # Intentar reabrir
            try:
                if self.cap:
                    self.cap.release()
                
                self.cap = cv2.VideoCapture(self.source)
                
                if isinstance(self.source, str) and 'http' in self.source:
                    self.cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
                
                if self.cap.isOpened():
                    print(f"✅ {self.name} reconectada")
                    return True
            except Exception as e:
                print(f"⚠️ Error en reconexión: {e}")
        else:
            print(f"❌ {self.name}: Máximo de intentos alcanzado")
            time.sleep(5)
        
        return False
    
    def get_frame(self):
        """
        Obtiene el frame actual de forma thread-safe
        
        Returns:
            numpy.ndarray: Frame actual o None
        """
        with self.lock:
            return self.current_frame.copy() if self.current_frame is not None else None
    
    def get_processed_frame(self):
        """
        Obtiene el frame ya procesado (con detección dibujada)
        
        Returns:
            numpy.ndarray: Frame procesado o None
        """
        with self.lock:
            return self.processed_frame.copy() if self.processed_frame is not None else None
    
    def set_processed_frame(self, frame):
        """
        Guarda el frame procesado para reutilizar
        
        Args:
            frame: Frame procesado
        """
        with self.lock:
            self.processed_frame = frame.copy() if frame is not None else None
            self.process_count += 1
    
    def start_recording(self):
        """
        Inicia la grabación de video (thread-safe)
        """
        with self.recording_lock:
            if self.recording:
                return
            
            try:
                # Crear nombre de archivo
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"caida_{self.location.replace(' ', '_')}_{timestamp}.avi"
                
                # Crear directorio si no existe
                os.makedirs(RECORDINGS_DIR, exist_ok=True)
                filepath = os.path.join(RECORDINGS_DIR, filename)
                
                # Obtener dimensiones del frame
                frame = self.get_frame()
                if frame is not None:
                    height, width = frame.shape[:2]
                    
                    # Crear VideoWriter
                    fourcc = cv2.VideoWriter_fourcc(*VIDEO_CODEC)
                    self.video_writer = cv2.VideoWriter(
                        filepath,
                        fourcc,
                        VIDEO_FPS,
                        (width, height)
                    )
                    
                    if self.video_writer.isOpened():
                        self.recording = True
                        print(f"📹 Grabando: {filename}")
                        
                        # Programar detención automática
                        self.recording_stop_timer = threading.Timer(
                            RECORDING_DURATION,
                            self.stop_recording
                        )
                        self.recording_stop_timer.daemon = True
                        self.recording_stop_timer.start()
                    else:
                        print(f"❌ No se pudo iniciar grabación en {self.name}")
                        self.video_writer = None
                        
            except Exception as e:
                print(f"❌ Error al iniciar grabación: {e}")
    
    def stop_recording(self):
        """
        Detiene la grabación de video (thread-safe)
        """
        with self.recording_lock:
            if self.recording and self.video_writer:
                try:
                    self.recording = False
                    self.video_writer.release()
                    self.video_writer = None
                    
                    # Cancelar timer si existe
                    if self.recording_stop_timer:
                        self.recording_stop_timer.cancel()
                        self.recording_stop_timer = None
                    
                    print(f"✅ Grabación detenida: {self.name}")
                except Exception as e:
                    print(f"⚠️ Error al detener grabación: {e}")
    
    def get_stats(self):
        """
        Obtiene estadísticas de la cámara
        
        Returns:
            dict: Diccionario con estadísticas
        """
        uptime = int(time.time() - self.start_time)
        
        return {
            'fps': int(self.fps),
            'frames': self.frame_count,
            'processed': self.process_count,
            'uptime': uptime,
            'battery': int(self.battery) if self.battery else None,
            'signal': self.signal_strength,
            'recording': self.recording,
            'efficiency': int(self.process_count / max(1, self.frame_count) * 100)
        }
    
    def stop(self):
        """
        Detiene la cámara y libera recursos
        """
        self.is_active = False
        
        # Detener grabación si está activa
        self.stop_recording()
        
        # Esperar a que termine el thread
        if self.capture_thread and self.capture_thread.is_alive():
            self.capture_thread.join(timeout=2)
        
        # Liberar cámara
        if self.cap:
            self.cap.release()
        
        print(f"✅ {self.name} detenida")

# ==================== FUNCIONES DE UTILIDAD ====================

def test_camera_connection(source):
    """
    Prueba si una cámara es accesible
    
    Args:
        source: Índice o URL de la cámara
        
    Returns:
        tuple: (success, width, height, fps)
    """
    try:
        cap = cv2.VideoCapture(source)
        
        if cap.isOpened():
            ret, frame = cap.read()
            if ret and frame is not None:
                width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                fps = int(cap.get(cv2.CAP_PROP_FPS))
                cap.release()
                return True, width, height, fps
        
        cap.release()
        return False, 0, 0, 0
        
    except Exception as e:
        print(f"Error probando cámara: {e}")
        return False, 0, 0, 0

def list_available_cameras(max_index=10):
    """
    Lista todas las cámaras disponibles
    
    Args:
        max_index: Máximo índice a probar
        
    Returns:
        list: Lista de índices de cámaras disponibles
    """
    available = []
    
    for i in range(max_index):
        success, w, h, fps = test_camera_connection(i)
        if success:
            available.append({
                'index': i,
                'width': w,
                'height': h,
                'fps': fps
            })
    
    return available