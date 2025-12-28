# -*- coding: utf-8 -*-
"""
CONFIGURACIÓN OPTIMIZADA - MÁXIMA FLUIDEZ
"""

# ==================== DETECCIÓN ====================
FALL_THRESHOLD = 0.35
ALERT_COOLDOWN = 10
RECORDING_DURATION = 10

# ==================== OPTIMIZACIÓN EXTREMA ====================
# Grid: Ligero pero detecta
GRID_PROCESS_FRAMES = 8              # 1 de cada 8 (rápido)
GRID_RESOLUTION = (320, 240)         # Baja resolución
GRID_MODEL_COMPLEXITY = 0            # Más ligero

# Expandida: Preciso
EXPANDED_PROCESS_FRAMES = 3          # 1 de cada 3 (preciso)
EXPANDED_RESOLUTION = (640, 480)     # Mejor resolución
EXPANDED_MODEL_COMPLEXITY = 1        # Más preciso

# Display
DISPLAY_RESOLUTION = (640, 480)
EXPANDED_DISPLAY = (900, 675)

GRID_FPS = 20
EXPANDED_FPS = 30
UI_UPDATE_INTERVAL = 50

# MediaPipe base
MIN_DETECTION_CONFIDENCE = 0.5
MIN_TRACKING_CONFIDENCE = 0.5

# Visual
DRAW_SKELETON_IN_GRID = False        # Solo cuadros
DRAW_SKELETON_IN_EXPANDED = True     # Skeleton completo

# ==================== CÁMARAS ====================
CAMERA_CONFIG = []

# ==================== GRABACIÓN ====================
RECORDINGS_DIR = 'recordings'
VIDEO_CODEC = 'MJPG'
VIDEO_FPS = 20

# ==================== AUDIO ====================
TTS_RATE = 150
TTS_VOLUME = 1.0
ALERT_SOUND_FREQUENCY = 1000
ALERT_SOUND_DURATION = 500

# ==================== INTERFAZ ====================
WINDOW_TITLE = "🚨 Sistema Multi-Cámara - Optimizado"
WINDOW_SIZE = "1400x900"

COLOR_BACKGROUND = '#1a1a1a'
COLOR_HEADER = '#d32f2f'
COLOR_PANEL = '#2d2d2d'
COLOR_FRAME = '#3d3d3d'
COLOR_TEXT = 'white'
COLOR_SUCCESS = '#4CAF50'
COLOR_WARNING = '#FF9800'
COLOR_DANGER = '#f44336'
COLOR_INFO = '#2196F3'

# ==================== RECONEXIÓN ====================
MAX_RECONNECT_ATTEMPTS = 5
RECONNECT_DELAY = 1

# ==================== FUNCIONES ====================
def get_enabled_cameras():
    return [cam for cam in CAMERA_CONFIG if cam.get('enabled', True)]

def get_camera_by_name(name):
    for cam in CAMERA_CONFIG:
        if cam['name'] == name:
            return cam
    return None

# ==================== INFO ====================
SYSTEM_VERSION = "2.0 Optimizado"
SYSTEM_AUTHOR = "Sistema Fluido"
SYSTEM_DESCRIPTION = "Máxima fluidez con detección completa"

# ==================== MENSAJES ====================
MESSAGES = {
    'startup': '🚀 Iniciando...',
    'camera_started': '✅ {name} iniciada',
    'camera_failed': '❌ Error: {name}',
    'fall_detected': '🚨 CAÍDA en {location}',
    'recording_started': '📹 Grabando: {filename}',
    'recording_stopped': '✅ Grabación finalizada: {name}',
    'reconnecting': '⚠️ Reconectando {name}...',
    'system_ready': '✅ Sistema listo - {count} cámara(s)',
}

# ==================== VALIDACIÓN ====================
def validate_config():
    errors = []
    if FALL_THRESHOLD < 0.1 or FALL_THRESHOLD > 0.8:
        errors.append('FALL_THRESHOLD inválido')
    if GRID_PROCESS_FRAMES < 1:
        errors.append('GRID_PROCESS_FRAMES inválido')
    return errors