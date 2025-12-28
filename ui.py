"""
=============================================================================
INTERFAZ GRÁFICA DEL SISTEMA DE MONITOREO - OPTIMIZADA
=============================================================================
Archivo: ui.py
Descripción: Interfaz optimizada para máxima fluidez
"""

import cv2
import time
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from datetime import datetime
from detector import annotate_frame
from config import (
    WINDOW_TITLE,
    WINDOW_SIZE,
    COLOR_BACKGROUND,
    COLOR_HEADER,
    COLOR_PANEL,
    COLOR_FRAME,
    COLOR_TEXT,
    COLOR_SUCCESS,
    COLOR_WARNING,
    COLOR_DANGER,
    UI_UPDATE_INTERVAL,
    GRID_PROCESS_FRAMES,
    EXPANDED_PROCESS_FRAMES,
    DISPLAY_RESOLUTION,
    EXPANDED_DISPLAY,
    DRAW_SKELETON_IN_GRID,
    DRAW_SKELETON_IN_EXPANDED
)

class MultiCameraMonitor:
    """
    Monitor principal optimizado
    
    Características:
    - Detección en TODAS las cámaras siempre
    - Grid ligero (1 de cada 8 frames)
    - Expandida precisa (1 de cada 3 frames)
    - Dual detector (ligero/preciso)
    """
    
    def __init__(self, cameras, fall_detector, alert_system):
        """
        Inicializa el monitor
        
        Args:
            cameras: Lista de objetos CameraStream
            fall_detector: Instancia de FallDetector (dual)
            alert_system: Instancia de AlertSystem
        """
        self.cameras = cameras
        self.fall_detector = fall_detector
        self.alert_system = alert_system
        
        # Estado
        self.is_running = False
        self.expanded_view = None
        self.frame_skip_counter = 0
        self.return_to_manager = False
        
        # UI Elements
        self.root = None
        self.video_labels = []
        self.info_labels = []
        self.alert_text = None
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura la interfaz principal"""
        self.root = tk.Tk()
        self.root.title(WINDOW_TITLE)
        self.root.geometry(WINDOW_SIZE)
        self.root.configure(bg=COLOR_BACKGROUND)
        
        # Header
        self._create_header()
        
        # Grid de cámaras
        self._create_camera_grid()
        
        # Panel de alertas
        self._create_alert_panel()
        
        # Botón de salir
        self._create_exit_button()
        
        # Configurar cierre
        self.root.protocol("WM_DELETE_WINDOW", self.close)
    
    def _create_header(self):
        """Crea el header del sistema"""
        header = tk.Frame(self.root, bg=COLOR_HEADER, height=60)
        header.pack(fill=tk.X, pady=(0, 10))
        header.pack_propagate(False)
        
        # Botón volver (izquierda)
        tk.Button(
            header,
            text="🔙 VOLVER A GESTOR",
            font=("Arial", 11, "bold"),
            bg='#FF9800',
            fg='white',
            cursor='hand2',
            command=self.return_to_manager_handler
        ).pack(side=tk.LEFT, padx=20)
        
        tk.Label(
            header,
            text="🚨 SISTEMA DE MONITOREO MULTI-CÁMARA",
            font=("Arial", 20, "bold"),
            bg=COLOR_HEADER,
            fg=COLOR_TEXT
        ).pack(expand=True)
    
    def _create_camera_grid(self):
        """Crea el grid de cámaras"""
        self.cameras_frame = tk.Frame(self.root, bg=COLOR_BACKGROUND)
        self.cameras_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        num_cameras = len(self.cameras)
        if num_cameras == 0:
            return
        
        # Calcular layout
        cols = 2 if num_cameras > 1 else 1
        rows = (num_cameras + 1) // 2
        
        for idx, camera in enumerate(self.cameras):
            row = idx // cols
            col = idx % cols
            
            # Frame de la cámara
            cam_frame = tk.Frame(
                self.cameras_frame,
                bg=COLOR_PANEL,
                relief=tk.RAISED,
                borderwidth=2
            )
            cam_frame.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
            
            # Header de la cámara
            header = tk.Frame(cam_frame, bg=COLOR_FRAME, height=40)
            header.pack(fill=tk.X)
            header.pack_propagate(False)
            
            info_label = tk.Label(
                header,
                text=f"{camera.name} | {camera.location}",
                font=("Arial", 10, "bold"),
                bg=COLOR_FRAME,
                fg=COLOR_TEXT
            )
            info_label.pack(side=tk.LEFT, padx=10)
            
            status_label = tk.Label(
                header,
                text=f"{camera.signal_type}",
                font=("Arial", 9),
                bg=COLOR_FRAME,
                fg=COLOR_SUCCESS
            )
            status_label.pack(side=tk.RIGHT, padx=10)
            
            self.info_labels.append((info_label, status_label))
            
            # Label del video
            video_label = tk.Label(cam_frame, bg='black', cursor='hand2')
            video_label.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
            
            # Click para expandir
            video_label.bind(
                '<Button-1>',
                lambda e, cam=camera: self.expand_camera(cam)
            )
            
            self.video_labels.append(video_label)
        
        # Configurar grid weights
        for i in range(cols):
            self.cameras_frame.columnconfigure(i, weight=1)
        for i in range(rows):
            self.cameras_frame.rowconfigure(i, weight=1)
    
    def _create_alert_panel(self):
        """Crea el panel de alertas"""
        alert_frame = tk.Frame(self.root, bg=COLOR_PANEL, height=150)
        alert_frame.pack(fill=tk.X, padx=10, pady=10)
        alert_frame.pack_propagate(False)
        
        tk.Label(
            alert_frame,
            text="📊 REGISTRO DE EVENTOS",
            font=("Arial", 14, "bold"),
            bg=COLOR_PANEL,
            fg=COLOR_TEXT
        ).pack(pady=5)
        
        self.alert_text = tk.Text(
            alert_frame,
            height=5,
            bg=COLOR_BACKGROUND,
            fg='#00ff00',
            font=("Consolas", 10),
            wrap=tk.WORD
        )
        self.alert_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
    
    def _create_exit_button(self):
        """Crea el botón de salir"""
        tk.Button(
            self.root,
            text="❌ CERRAR SISTEMA",
            font=("Arial", 12, "bold"),
            bg='#c62828',
            fg=COLOR_TEXT,
            command=self.close,
            cursor='hand2'
        ).pack(pady=10)
    
    def expand_camera(self, camera):
        """
        Expande una cámara a vista completa
        
        Args:
            camera: Objeto CameraStream a expandir
        """
        if self.expanded_view is None or not self.expanded_view.is_active:
            self.expanded_view = ExpandedView(
                camera,
                self.fall_detector,
                self.alert_system
            )
            self.expanded_view.show()
    
    def log_alert(self, message):
        """
        Registra un mensaje en el panel de alertas
        
        Args:
            message: Mensaje a registrar
        """
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        
        self.alert_text.insert(tk.END, log_message)
        self.alert_text.see(tk.END)
        
        # Mantener solo últimas 50 líneas
        lines = self.alert_text.get("1.0", tk.END).split('\n')
        if len(lines) > 50:
            self.alert_text.delete("1.0", "2.0")
    
    def update_frames(self):
        """
        Actualiza todos los frames - OPTIMIZADO
        
        TODAS las cámaras detectan SIEMPRE:
        - Grid: Ligero (1 de cada 8) pero detecta caídas
        - Expandida: Preciso (1 de cada 3) con skeleton
        """
        if not self.is_running:
            return
        
        self.frame_skip_counter += 1
        
        # Determinar frecuencia según si hay vista expandida
        if self.expanded_view and self.expanded_view.is_active:
            # Hay expandida: Grid más ligero
            should_process_grid = (self.frame_skip_counter >= GRID_PROCESS_FRAMES)
        else:
            # Solo grid: Un poco más activo
            should_process_grid = (self.frame_skip_counter >= max(1, GRID_PROCESS_FRAMES // 2))
        
        if should_process_grid:
            self.frame_skip_counter = 0
        
        for idx, camera in enumerate(self.cameras):
            frame = camera.get_frame()
            
            if frame is not None:
                display_frame = frame.copy()
                
                # PROCESAR TODAS LAS CÁMARAS SIEMPRE (modo grid ligero)
                if should_process_grid:
                    # Modo GRID (ligero pero detecta)
                    results = self.fall_detector.process_frame(frame, mode='grid')
                    
                    if results and results.pose_landmarks:
                        camera.person_detected = True
                        
                        # Solo cuadro en grid (no skeleton completo)
                        display_frame = self.fall_detector.draw_landmarks(
                            display_frame,
                            results,
                            draw_skeleton=DRAW_SKELETON_IN_GRID
                        )
                        
                        # DETECTAR CAÍDAS EN TODAS LAS CÁMARAS
                        is_fall, head_y, hip_y, body_height = self.fall_detector.detect_fall(
                            results.pose_landmarks.landmark,
                            display_frame.shape[1],
                            display_frame.shape[0]
                        )
                        
                        camera.fall_detected = is_fall
                        
                        if is_fall:
                            display_frame = annotate_frame(
                                display_frame,
                                "CAIDA!",
                                "",
                                (0, 0, 255)
                            )
                            
                            # Trigger alerta
                            if self.alert_system.trigger_alert(camera.name, camera.location):
                                self.log_alert(f"🚨 CAÍDA en {camera.location} ({camera.name})")
                                camera.start_recording()
                        else:
                            display_frame = annotate_frame(
                                display_frame,
                                "OK",
                                "",
                                (0, 255, 0)
                            )
                    else:
                        camera.person_detected = False
                        display_frame = annotate_frame(
                            display_frame,
                            "Sin deteccion",
                            "",
                            (0, 165, 255)
                        )
                    
                    # Guardar frame procesado para reutilizar
                    camera.set_processed_frame(display_frame)
                else:
                    # Reutilizar frame procesado anterior
                    processed = camera.get_processed_frame()
                    if processed is not None:
                        display_frame = processed
                
                # Info adicional
                stats = camera.get_stats()
                info = f"{camera.signal_type}"
                if stats['battery']:
                    info += f" | {stats['battery']}%"
                
                cv2.putText(
                    display_frame,
                    info,
                    (20, display_frame.shape[0] - 20),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (255, 255, 255),
                    1
                )
                
                # Convertir y mostrar (optimizado)
                display_frame = cv2.cvtColor(display_frame, cv2.COLOR_BGR2RGB)
                display_frame = cv2.resize(display_frame, DISPLAY_RESOLUTION)
                img = Image.fromarray(display_frame)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.video_labels[idx].imgtk = imgtk
                self.video_labels[idx].configure(image=imgtk)
                
                # Actualizar color de estado
                status_color = COLOR_SUCCESS if camera.person_detected else COLOR_WARNING
                if camera.fall_detected:
                    status_color = COLOR_DANGER
                
                self.info_labels[idx][1].configure(fg=status_color)
        
        # Siguiente actualización
        self.root.after(UI_UPDATE_INTERVAL, self.update_frames)
    
    def start(self):
        """Inicia el monitoreo"""
        self.is_running = True
        self.log_alert(f"🎥 Monitoreando {len(self.cameras)} cámara(s)")
        self.log_alert(f"⚡ Grid: 1/{GRID_PROCESS_FRAMES} frames | Expandida: 1/{EXPANDED_PROCESS_FRAMES} frames")
        self.log_alert(f"✅ TODAS las cámaras detectan siempre")
        self.update_frames()
    
    def return_to_manager_handler(self):
        """Handler para volver al gestor de cámaras"""
        result = messagebox.askyesno(
            "Volver al Gestor",
            "¿Detener el monitoreo y volver al gestor de cámaras?\n\n"
            "Podrás agregar/editar/eliminar cámaras."
        )
        
        if result:
            self.return_to_manager = True
            self.close()
    
    def close(self):
        """Cierra el sistema"""
        self.is_running = False
        
        # Cerrar vista expandida si existe
        if self.expanded_view and self.expanded_view.is_active:
            self.expanded_view.close()
        
        self.root.quit()
        self.root.destroy()
    
    def run(self):
        """Ejecuta el loop principal de Tkinter"""
        self.root.mainloop()


class ExpandedView:
    """
    Vista expandida OPTIMIZADA de una cámara individual
    
    Características:
    - Procesamiento más frecuente (1 de cada 3)
    - Mejor resolución (640x480)
    - Skeleton completo
    - Model complexity 1 (más preciso)
    """
    
    def __init__(self, camera, fall_detector, alert_system):
        """
        Inicializa la vista expandida
        
        Args:
            camera: CameraStream a mostrar
            fall_detector: FallDetector dual
            alert_system: AlertSystem para historial
        """
        self.camera = camera
        self.fall_detector = fall_detector
        self.alert_system = alert_system
        self.window = None
        self.is_active = False
        self.frame_skip_counter = 0
        
        self.video_label = None
        self.stats_text = None
    
    def show(self):
        """Muestra la ventana expandida"""
        self.window = tk.Toplevel()
        self.window.title(f"🔍 Vista Detallada - {self.camera.name}")
        self.window.geometry("1200x800")
        self.window.configure(bg=COLOR_BACKGROUND)
        
        # Header
        header = tk.Frame(self.window, bg=COLOR_PANEL, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text=f"🔍 {self.camera.name} - {self.camera.location}",
            font=("Arial", 16, "bold"),
            bg=COLOR_PANEL,
            fg=COLOR_TEXT
        ).pack(side=tk.LEFT, padx=20)
        
        tk.Label(
            header,
            text="⚡ MODO PRECISO",
            font=("Arial", 11, "bold"),
            bg=COLOR_PANEL,
            fg='#FFD700'
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            header,
            text="← REGRESAR",
            font=("Arial", 12, "bold"),
            bg=COLOR_SUCCESS,
            fg=COLOR_TEXT,
            command=self.close,
            cursor='hand2'
        ).pack(side=tk.RIGHT, padx=20)
        
        # Frame principal
        main_frame = tk.Frame(self.window, bg=COLOR_BACKGROUND)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Video (80%)
        video_frame = tk.Frame(main_frame, bg=COLOR_PANEL)
        video_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        self.video_label = tk.Label(video_frame, bg='black')
        self.video_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Panel de stats (20%)
        stats_frame = tk.Frame(main_frame, bg=COLOR_PANEL, width=250)
        stats_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=(5, 0))
        stats_frame.pack_propagate(False)
        
        tk.Label(
            stats_frame,
            text="📊 ESTADÍSTICAS",
            font=("Arial", 12, "bold"),
            bg=COLOR_PANEL,
            fg=COLOR_TEXT
        ).pack(pady=10)
        
        self.stats_text = tk.Text(
            stats_frame,
            bg=COLOR_BACKGROUND,
            fg='#00ff00',
            font=("Consolas", 9),
            wrap=tk.WORD
        )
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.is_active = True
        self.update_view()
        
        self.window.protocol("WM_DELETE_WINDOW", self.close)
    
    def update_view(self):
        """Actualiza vista expandida - MODO PRECISO"""
        if not self.is_active:
            return
        
        frame = self.camera.get_frame()
        
        if frame is not None:
            self.frame_skip_counter += 1
            
            # Procesar más frecuente en expandida (1 de cada 3)
            if self.frame_skip_counter >= EXPANDED_PROCESS_FRAMES:
                self.frame_skip_counter = 0
                
                # Modo EXPANDIDO (preciso, mejor resolución, skeleton completo)
                results = self.fall_detector.process_frame(frame, mode='expanded')
                
                if results and results.pose_landmarks:
                    self.camera.person_detected = True
                    
                    # Skeleton COMPLETO en expandida
                    frame = self.fall_detector.draw_landmarks(
                        frame,
                        results,
                        draw_skeleton=DRAW_SKELETON_IN_EXPANDED
                    )
                    
                    is_fall, _, _, _ = self.fall_detector.detect_fall(
                        results.pose_landmarks.landmark,
                        frame.shape[1],
                        frame.shape[0]
                    )
                    
                    self.camera.fall_detected = is_fall
                    
                    if is_fall:
                        frame = annotate_frame(frame, "CAIDA DETECTADA!!!", "", (0, 0, 255))
                        
                        if self.alert_system.trigger_alert(self.camera.name, self.camera.location):
                            self.camera.start_recording()
                    else:
                        frame = annotate_frame(frame, "Persona OK", "", (0, 255, 0))
                else:
                    self.camera.person_detected = False
                    frame = annotate_frame(frame, "Sin deteccion", "", (0, 165, 255))
                
                # Guardar procesado
                self.camera.set_processed_frame(frame)
            else:
                # Reutilizar frame procesado
                processed = self.camera.get_processed_frame()
                if processed is not None:
                    frame = processed
        
        # Mostrar
        if frame is not None:
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame = cv2.resize(frame, EXPANDED_DISPLAY)
            img = Image.fromarray(frame)
            imgtk = ImageTk.PhotoImage(image=img)
            
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
            
            self._update_stats()
        
        if self.is_active:
            self.window.after(33, self.update_view)  # 30 FPS
    
    def _update_stats(self):
        """Actualiza el panel de estadísticas"""
        stats = self.camera.get_stats()
        history = self.alert_system.get_recent_alerts(5)
        
        stats_text = f"""
CÁMARA: {self.camera.name}
UBICACIÓN: {self.camera.location}
TIPO: {self.camera.signal_type}
{'─'*30}

⚡ MODO: PRECISO
  Procesa: 1/{EXPANDED_PROCESS_FRAMES} frames
  Resolución: {EXPANDED_DISPLAY[0]}x{EXPANDED_DISPLAY[1]}
  Skeleton: Completo

📊 RENDIMIENTO:
  FPS: {stats['fps']}
  Frames: {stats['frames']}
  Procesados: {stats['processed']}
  Eficiencia: {stats['efficiency']}%
  Tiempo: {stats['uptime']}s

📡 CONEXIÓN:
  Señal: {stats['signal']} dBm
  {'Batería: ' + str(stats['battery']) + '%' if stats['battery'] else 'AC Power'}

👤 DETECCIÓN:
  Persona: {'✅ Detectada' if self.camera.person_detected else '❌ No'}
  Caída: {'🚨 ALERTA' if self.camera.fall_detected else '✅ Normal'}
  Grabando: {'🔴 SÍ' if stats['recording'] else '⚪ NO'}

{'─'*30}

📜 ÚLTIMAS ALERTAS:
"""
        for alert in history:
            stats_text += f"\n[{alert['time']}] {alert['location']}"
        
        self.stats_text.delete('1.0', tk.END)
        self.stats_text.insert('1.0', stats_text)
    
    def close(self):
        """Cierra la vista expandida"""
        self.is_active = False
        if self.window:
            self.window.destroy()