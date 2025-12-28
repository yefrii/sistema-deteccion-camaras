"""
=============================================================================
SISTEMA DE MONITOREO MULTI-CÁMARA CON DETECCIÓN DE CAÍDAS
=============================================================================
Archivo: main.py
Descripción: Punto de entrada principal del sistema
Autor: Tu Nombre
Versión: 2.0 Optimizada

INSTRUCCIONES:
1. Configura tus cámaras en config.py
2. Ejecuta: python main.py
3. Haz clic en cualquier cámara para expandir
4. Presiona el botón rojo para salir

REQUISITOS:
- Python 3.7+
- opencv-python
- mediapipe
- pillow
- pyttsx3 (opcional, para voz)
- pygame (opcional, para sonido)
"""

import sys
import os
import cv2
from config import (
    CAMERA_CONFIG,
    get_enabled_cameras,
    validate_config,
    SYSTEM_VERSION,
    MESSAGES
)
from detector import FallDetector
from camera import CameraStream
from alerts import AlertSystem
from ui import MultiCameraMonitor

def print_banner():
    """Imprime el banner del sistema"""
    print("=" * 70)
    print("🚨 SISTEMA DE MONITOREO MULTI-CÁMARA")
    print("   CON DETECCIÓN DE CAÍDAS")
    print("=" * 70)
    print(f"Versión: {SYSTEM_VERSION}")
    print("=" * 70)
    print()

def print_camera_info(cameras):
    """
    Imprime información de las cámaras configuradas
    
    Args:
        cameras: Lista de configuraciones de cámaras
    """
    print("📹 Cámaras configuradas:")
    print()
    
    for idx, config in enumerate(cameras, 1):
        print(f"   {idx}. {config['name']} - {config['location']}")
        print(f"      Tipo: {config['type']} | Señal: {config['signal']}")
        print(f"      Source: {config['source']}")
        print()

def validate_system():
    """
    Valida la configuración del sistema
    
    Returns:
        bool: True si la configuración es válida
    """
    print("🔍 Validando configuración...")
    
    errors = validate_config()
    
    if errors:
        print("\n❌ ERRORES EN LA CONFIGURACIÓN:")
        for error in errors:
            print(f"   • {error}")
        print()
        return False
    
    print("✅ Configuración válida")
    print()
    return True

def initialize_cameras(camera_configs):
    """
    Inicializa todas las cámaras
    
    Args:
        camera_configs: Lista de configuraciones
        
    Returns:
        list: Lista de objetos CameraStream inicializados
    """
    print("🎬 Inicializando cámaras...")
    print()
    
    cameras = []
    
    for idx, config in enumerate(camera_configs):
        camera = CameraStream(config, idx)
        
        if camera.start():
            cameras.append(camera)
            print(MESSAGES['camera_started'].format(name=config['name']))
        else:
            print(MESSAGES['camera_failed'].format(name=config['name']))
    
    print()
    
    if len(cameras) == 0:
        print("❌ No se pudo iniciar ninguna cámara")
        return None
    
    print(MESSAGES['system_ready'].format(count=len(cameras)))
    print()
    
    return cameras

def print_usage_tips():
    """Imprime consejos de uso"""
    print("💡 CONSEJOS DE USO:")
    print("   • Haz clic en cualquier cámara para verla en detalle")
    print("   • Las grabaciones se guardan en /recordings/")
    print("   • Presiona el botón rojo para cerrar el sistema")
    print("   • El sistema procesa 1 de cada N frames para velocidad")
    print()

def main():
    """Función principal del sistema"""
    
    # Banner
    print_banner()
    
    # Loop principal - permite volver al gestor
    while True:
        # Mostrar gestor de cámaras
        print("🎛️ Abriendo gestor de cámaras...")
        print("   Configura tus cámaras en la ventana que se abrirá")
        print()
        
        from camera_manager import CameraManagerWindow
        
        manager = CameraManagerWindow()
        manager.show()
        
        # Obtener cámaras configuradas
        camera_configs = manager.get_cameras()
        
        if len(camera_configs) == 0:
            print("❌ No se seleccionaron cámaras. Saliendo...")
            break
        
        # Mostrar info de cámaras
        print_camera_info(camera_configs)
        
        # Inicializar detector
        print("🦾 Inicializando detector de caídas...")
        fall_detector = FallDetector()
        print()
        
        # Inicializar sistema de alertas
        print("🔔 Inicializando sistema de alertas...")
        alert_system = AlertSystem()
        print()
        
        # Inicializar cámaras
        cameras = initialize_cameras(camera_configs)
        
        if cameras is None:
            print("❌ Error iniciando cámaras. Volviendo al gestor...")
            continue
        
        # Dar tiempo a que las cámaras se estabilicen
        import time
        print("⏳ Estabilizando cámaras...")
        time.sleep(2)
        print("✅ Cámaras estabilizadas")
        print()
        
        # Tips de uso
        print_usage_tips()
        
        print("=" * 70)
        print("🚀 INICIANDO INTERFAZ GRÁFICA...")
        print("=" * 70)
        print()
        
        # Crear y ejecutar monitor
        try:
            monitor = MultiCameraMonitor(cameras, fall_detector, alert_system)
            monitor.start()
            monitor.run()
            
            # Verificar si se debe volver al gestor
            if not monitor.return_to_manager:
                # Usuario cerró normalmente, salir
                break
            
            # Usuario quiere volver al gestor
            print("\n🔙 Volviendo al gestor de cámaras...")
            print("=" * 70)
            print()
            
        except KeyboardInterrupt:
            print("\n\n⚠️ Sistema interrumpido por el usuario")
            break
            
        except Exception as e:
            print(f"\n\n❌ Error crítico: {e}")
            import traceback
            traceback.print_exc()
            break
            
        finally:
            # Limpieza
            print("\n🛑 Deteniendo cámaras...")
            
            # Detener cámaras
            for camera in cameras:
                camera.stop()
            
            # Cerrar detector
            fall_detector.close()
            
            # Cerrar alertas
            alert_system.close()
            
            # Cerrar todas las ventanas de OpenCV
            cv2.destroyAllWindows()
    
    # Mensaje final
    print("\n✅ Sistema finalizado correctamente")
    print(f"📊 Grabaciones guardadas en: {os.path.abspath('recordings')}")
    print("\n👋 Hasta luego\n")
    
    if len(camera_configs) == 0:
        print("❌ No hay cámaras habilitadas en config.py")
        sys.exit(1)
    
    # Mostrar info de cámaras
    print_camera_info(camera_configs)
    
    # Inicializar detector
    print("🦾 Inicializando detector de caídas...")
    fall_detector = FallDetector()
    print()
    
    # Inicializar sistema de alertas
    print("🔔 Inicializando sistema de alertas...")
    alert_system = AlertSystem()
    print()
    
    # Inicializar cámaras
    cameras = initialize_cameras(camera_configs)
    
    if cameras is None:
        sys.exit(1)
    
    # Dar tiempo a que las cámaras se estabilicen
    import time
    print("⏳ Estabilizando cámaras...")
    time.sleep(2)
    print("✅ Cámaras estabilizadas")
    print()
    
    # Tips de uso
    print_usage_tips()
    
    print("=" * 70)
    print("🚀 INICIANDO INTERFAZ GRÁFICA...")
    print("=" * 70)
    print()
    
    # Crear y ejecutar monitor
    try:
        monitor = MultiCameraMonitor(cameras, fall_detector, alert_system)
        monitor.start()
        monitor.run()
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Sistema interrumpido por el usuario")
        
    except Exception as e:
        print(f"\n\n❌ Error crítico: {e}")
        import traceback
        traceback.print_exc()
        
    finally:
        # Limpieza
        print("\n🛑 Cerrando sistema...")
        
        # Detener cámaras
        for camera in cameras:
            camera.stop()
        
        # Cerrar detector
        fall_detector.close()
        
        # Cerrar alertas
        alert_system.close()
        
        # Cerrar todas las ventanas de OpenCV
        cv2.destroyAllWindows()
        
        print("✅ Sistema finalizado correctamente")
        print(f"📊 Grabaciones guardadas en: {os.path.abspath('recordings')}")
        print("\n👋 Hasta luego\n")

if __name__ == "__main__":
    main()