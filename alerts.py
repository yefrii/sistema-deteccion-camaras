"""
=============================================================================
SISTEMA DE ALERTAS (AUDIO + VISUAL + HISTORIAL)
=============================================================================
Archivo: alerts.py
Descripción: Sistema de alertas con sonido, voz y registro
"""

import time
import threading
import numpy as np
from datetime import datetime
from collections import deque
from config import (
    ALERT_COOLDOWN,
    TTS_RATE,
    TTS_VOLUME,
    ALERT_SOUND_FREQUENCY,
    ALERT_SOUND_DURATION
)

# Intentar importar TTS
try:
    import pyttsx3
    TTS_AVAILABLE = True
except ImportError:
    TTS_AVAILABLE = False
    print("⚠️ pyttsx3 no disponible - alertas de voz deshabilitadas")

# Intentar importar pygame para sonido
try:
    import pygame
    pygame.mixer.init()
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False
    print("⚠️ pygame no disponible - usando beep del sistema")

class AlertSystem:
    """
    Sistema completo de alertas con:
    - Sonido de alerta
    - Voz text-to-speech
    - Cooldown para evitar spam
    - Historial de eventos
    """
    
    def __init__(self):
        """Inicializa el sistema de alertas"""
        self.last_alert_time = {}
        self.alert_active = False
        self.alert_lock = threading.Lock()
        self.alert_history = deque(maxlen=50)
        
        # Inicializar motor de voz
        if TTS_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty('rate', TTS_RATE)
                self.engine.setProperty('volume', TTS_VOLUME)
                print("✅ Motor de voz inicializado")
            except Exception as e:
                print(f"⚠️ Error iniciando TTS: {e}")
                self.engine = None
        else:
            self.engine = None
    
    def play_alert_sound(self):
        """
        Reproduce sonido de alerta de emergencia
        """
        if PYGAME_AVAILABLE:
            try:
                # Generar beep de emergencia
                sample_rate = 22050
                duration_sec = ALERT_SOUND_DURATION / 1000
                
                n_samples = int(duration_sec * sample_rate)
                t = np.linspace(0, duration_sec, n_samples)
                
                # Generar onda sinusoidal
                wave = np.sin(2 * np.pi * ALERT_SOUND_FREQUENCY * t)
                wave = (wave * 32767).astype(np.int16)
                
                # Crear y reproducir sonido
                sound = pygame.sndarray.make_sound(wave)
                sound.play()
                time.sleep(0.5)
                sound.play()  # Segundo beep
                
            except Exception as e:
                print(f"⚠️ Error reproduciendo sonido: {e}")
                # Fallback: beep del sistema
                self._system_beep()
        else:
            # Usar beep del sistema
            self._system_beep()
    
    def _system_beep(self):
        """Beep del sistema (fallback)"""
        print('\a' * 3)
    
    def speak_alert(self, message):
        """
        Habla el mensaje de alerta usando TTS
        
        Args:
            message: Texto a hablar
        """
        if self.engine:
            try:
                self.engine.say(message)
                self.engine.runAndWait()
            except Exception as e:
                print(f"⚠️ Error en TTS: {e}")
    
    def trigger_alert(self, camera_name, location):
        """
        Activa una alerta completa (sonido + voz + registro)
        
        Args:
            camera_name: Nombre de la cámara
            location: Ubicación de la caída
            
        Returns:
            bool: True si se activó, False si está en cooldown
        """
        current_time = time.time()
        
        # Verificar cooldown
        if camera_name in self.last_alert_time:
            elapsed = current_time - self.last_alert_time[camera_name]
            if elapsed < ALERT_COOLDOWN:
                return False
        
        # Lock para evitar alertas simultáneas
        with self.alert_lock:
            if self.alert_active:
                return False
            
            self.alert_active = True
            self.last_alert_time[camera_name] = current_time
            
            # Crear mensaje
            timestamp = datetime.now().strftime("%H:%M:%S")
            alert_msg = f"ALERTA! Caída detectada en {location}"
            
            # Guardar en historial
            self.alert_history.append({
                'time': timestamp,
                'camera': camera_name,
                'location': location,
                'message': alert_msg
            })
            
            # Imprimir en consola
            print("\n" + "="*70)
            print(f"🚨 {alert_msg}")
            print(f"⏰ Hora: {timestamp}")
            print(f"📹 Cámara: {camera_name}")
            print("="*70 + "\n")
            
            # Reproducir sonido en thread separado
            threading.Thread(
                target=self.play_alert_sound,
                daemon=True,
                name="AlertSound"
            ).start()
            
            # Hablar en thread separado
            if self.engine:
                threading.Thread(
                    target=self.speak_alert,
                    args=(alert_msg,),
                    daemon=True,
                    name="AlertVoice"
                ).start()
            
            # Resetear flag después de 2 segundos
            def reset_flag():
                time.sleep(2)
                with self.alert_lock:
                    self.alert_active = False
            
            threading.Thread(target=reset_flag, daemon=True).start()
            
            return True
    
    def get_history(self):
        """
        Obtiene el historial de alertas
        
        Returns:
            list: Lista de alertas
        """
        return list(self.alert_history)
    
    def get_recent_alerts(self, count=5):
        """
        Obtiene las últimas N alertas
        
        Args:
            count: Número de alertas a obtener
            
        Returns:
            list: Últimas alertas
        """
        return list(reversed(self.alert_history))[:count]
    
    def clear_history(self):
        """Limpia el historial de alertas"""
        self.alert_history.clear()
    
    def get_alert_count(self):
        """
        Obtiene el número total de alertas
        
        Returns:
            int: Número de alertas
        """
        return len(self.alert_history)
    
    def get_alerts_by_location(self, location):
        """
        Obtiene alertas de una ubicación específica
        
        Args:
            location: Ubicación a filtrar
            
        Returns:
            list: Alertas de esa ubicación
        """
        return [
            alert for alert in self.alert_history 
            if alert['location'] == location
        ]
    
    def close(self):
        """Cierra el sistema de alertas"""
        if self.engine:
            try:
                self.engine.stop()
            except:
                pass
        print("✅ Sistema de alertas cerrado")

# ==================== FUNCIONES DE UTILIDAD ====================

def format_alert_message(alert):
    """
    Formatea un mensaje de alerta para mostrar
    
    Args:
        alert: Diccionario con datos de la alerta
        
    Returns:
        str: Mensaje formateado
    """
    return f"[{alert['time']}] {alert['location']} - {alert['camera']}"

def get_alert_summary(alerts):
    """
    Genera un resumen de alertas
    
    Args:
        alerts: Lista de alertas
        
    Returns:
        dict: Resumen con estadísticas
    """
    if not alerts:
        return {
            'total': 0,
            'by_location': {},
            'by_camera': {}
        }
    
    # Contar por ubicación
    by_location = {}
    for alert in alerts:
        loc = alert['location']
        by_location[loc] = by_location.get(loc, 0) + 1
    
    # Contar por cámara
    by_camera = {}
    for alert in alerts:
        cam = alert['camera']
        by_camera[cam] = by_camera.get(cam, 0) + 1
    
    return {
        'total': len(alerts),
        'by_location': by_location,
        'by_camera': by_camera
    }