"""
=============================================================================
GESTOR VISUAL DE CÁMARAS - INTERFAZ GRÁFICA
=============================================================================
Archivo: camera_manager.py
Descripción: Ventana para agregar/editar/eliminar cámaras visualmente
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from camera import test_camera_connection

class CameraManagerWindow:
    """
    Ventana de gestión de cámaras
    """
    
    def __init__(self):
        self.cameras = []
        self.cameras_file = 'cameras.json'
        self.selected_cameras = []
        
        self.window = None
        self.tree = None
        
        self.load_cameras()
    
    def load_cameras(self):
        """Carga cámaras desde el archivo JSON"""
        if os.path.exists(self.cameras_file):
            try:
                with open(self.cameras_file, 'r', encoding='utf-8') as f:
                    self.cameras = json.load(f)
                print(f"✅ Cargadas {len(self.cameras)} cámaras desde {self.cameras_file}")
            except Exception as e:
                print(f"⚠️ Error cargando cámaras: {e}")
                self.cameras = []
        else:
            print("🔍 Detectando cámara de laptop...")
            self.cameras = []
            
            success, w, h, fps = test_camera_connection(0)
            if success:
                self.cameras.append({
                    'name': '💻 Laptop',
                    'location': 'Monitor',
                    'source': '0',
                    'signal': 'WiFi',
                    'type': 'local',
                    'enabled': True
                })
                print(f"✅ Cámara laptop detectada: {w}x{h}")
            
            self.save_cameras()
    
    def save_cameras(self):
        """Guarda cámaras en el archivo JSON"""
        try:
            with open(self.cameras_file, 'w', encoding='utf-8') as f:
                json.dump(self.cameras, f, indent=4, ensure_ascii=False)
            print(f"✅ Cámaras guardadas en {self.cameras_file}")
            return True
        except Exception as e:
            print(f"❌ Error guardando cámaras: {e}")
            return False
    
    def show(self):
        """Muestra la ventana de gestión"""
        self.window = tk.Tk()
        self.window.title("📹 Gestor de Cámaras")
        self.window.geometry("900x650")
        self.window.configure(bg='#1a1a1a')
        
        self._create_header()
        self._create_camera_list()
        self._create_action_buttons()
        self._create_footer()
        
        self.window.mainloop()
    
    def _create_header(self):
        """Crea el header"""
        header = tk.Frame(self.window, bg='#d32f2f', height=80)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        tk.Label(
            header,
            text="📹 GESTOR DE CÁMARAS",
            font=("Arial", 24, "bold"),
            bg='#d32f2f',
            fg='white'
        ).pack(pady=10)
        
        tk.Label(
            header,
            text="Agrega, edita o elige qué cámaras ver en el monitor",
            font=("Arial", 11),
            bg='#d32f2f',
            fg='white'
        ).pack()
    
    def _create_camera_list(self):
        """Crea la lista de cámaras"""
        list_frame = tk.Frame(self.window, bg='#2d2d2d')
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        tk.Label(
            list_frame,
            text="🎥 Cámaras Configuradas:",
            font=("Arial", 14, "bold"),
            bg='#2d2d2d',
            fg='white'
        ).pack(anchor='w', pady=(0, 10))
        
        tree_frame = tk.Frame(list_frame, bg='#2d2d2d')
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(tree_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        style = ttk.Style()
        style.theme_use('clam')
        style.configure(
            "Treeview",
            background="#1a1a1a",
            foreground="white",
            fieldbackground="#1a1a1a",
            font=("Arial", 10)
        )
        style.configure("Treeview.Heading", font=("Arial", 11, "bold"))
        
        columns = ('name', 'location', 'source', 'signal', 'type', 'status')
        self.tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show='headings',
            yscrollcommand=scrollbar.set,
            selectmode='browse'
        )
        
        self.tree.heading('name', text='Nombre')
        self.tree.heading('location', text='Ubicación')
        self.tree.heading('source', text='Source/IP')
        self.tree.heading('signal', text='Señal')
        self.tree.heading('type', text='Tipo')
        self.tree.heading('status', text='Estado')
        
        self.tree.column('name', width=150)
        self.tree.column('location', width=120)
        self.tree.column('source', width=200)
        self.tree.column('signal', width=80)
        self.tree.column('type', width=100)
        self.tree.column('status', width=100)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.tree.yview)
        
        self.refresh_tree()
    
    def refresh_tree(self):
        """Actualiza la lista"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for idx, cam in enumerate(self.cameras):
            status = "✅ Activa" if cam.get('enabled', True) else "⚪ Inactiva"
            self.tree.insert(
                '',
                tk.END,
                iid=str(idx),
                values=(
                    cam['name'],
                    cam['location'],
                    cam['source'],
                    cam['signal'],
                    cam['type'],
                    status
                )
            )
    
    def _create_action_buttons(self):
        """Crea los botones"""
        button_frame = tk.Frame(self.window, bg='#2d2d2d')
        button_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        # Fila 1
        row1 = tk.Frame(button_frame, bg='#2d2d2d')
        row1.pack(fill=tk.X, pady=5)
        
        tk.Button(
            row1,
            text="➕ AGREGAR CÁMARA",
            font=("Arial", 12, "bold"),
            bg='#4CAF50',
            fg='white',
            cursor='hand2',
            command=self.add_camera,
            width=20
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            row1,
            text="✏️ EDITAR",
            font=("Arial", 12, "bold"),
            bg='#2196F3',
            fg='white',
            cursor='hand2',
            command=self.edit_camera,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            row1,
            text="🗑️ ELIMINAR",
            font=("Arial", 12, "bold"),
            bg='#f44336',
            fg='white',
            cursor='hand2',
            command=self.delete_camera,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            row1,
            text="🔍 PROBAR",
            font=("Arial", 12, "bold"),
            bg='#FF9800',
            fg='white',
            cursor='hand2',
            command=self.test_camera,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        # Fila 2
        row2 = tk.Frame(button_frame, bg='#2d2d2d')
        row2.pack(fill=tk.X, pady=5)
        
        tk.Label(
            row2,
            text="👁️ Controles de visualización:",
            font=("Arial", 10, "bold"),
            bg='#2d2d2d',
            fg='white'
        ).pack(side=tk.LEFT, padx=10)
        
        tk.Button(
            row2,
            text="✅ ACTIVAR",
            font=("Arial", 11, "bold"),
            bg='#4CAF50',
            fg='white',
            cursor='hand2',
            command=self.toggle_camera_on,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            row2,
            text="⚪ DESACTIVAR",
            font=("Arial", 11, "bold"),
            bg='#757575',
            fg='white',
            cursor='hand2',
            command=self.toggle_camera_off,
            width=15
        ).pack(side=tk.LEFT, padx=5)
    
    def _create_footer(self):
        """Crea el footer"""
        footer = tk.Frame(self.window, bg='#1a1a1a', height=80)
        footer.pack(fill=tk.X, pady=10)
        footer.pack_propagate(False)
        
        tk.Button(
            footer,
            text="▶️ INICIAR MONITOREO",
            font=("Arial", 16, "bold"),
            bg='#4CAF50',
            fg='white',
            cursor='hand2',
            command=self.start_monitoring,
            width=25,
            height=2
        ).pack(pady=10)
    
    def add_camera(self):
        """Agregar cámara"""
        CameraFormWindow(self, mode='add')
    
    def edit_camera(self):
        """Editar cámara"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Selecciona una cámara")
            return
        
        idx = int(selection[0])
        camera = self.cameras[idx]
        CameraFormWindow(self, mode='edit', camera=camera, index=idx)
    
    def delete_camera(self):
        """Eliminar cámara"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Selecciona una cámara")
            return
        
        idx = int(selection[0])
        camera = self.cameras[idx]
        
        result = messagebox.askyesno(
            "Confirmar",
            f"¿Eliminar '{camera['name']}'?"
        )
        
        if result:
            del self.cameras[idx]
            self.save_cameras()
            self.refresh_tree()
            messagebox.showinfo("Éxito", "Cámara eliminada")
    
    def test_camera(self):
        """Probar conexión"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Selecciona una cámara")
            return
        
        idx = int(selection[0])
        camera = self.cameras[idx]
        
        source = camera['source']
        if source.isdigit():
            source = int(source)
        
        messagebox.showinfo("Probando...", f"Probando {camera['name']}...")
        
        success, width, height, fps = test_camera_connection(source)
        
        if success:
            messagebox.showinfo(
                "✅ Conexión Exitosa",
                f"Cámara: {camera['name']}\n"
                f"Resolución: {width}x{height}\n"
                f"FPS: {fps}"
            )
        else:
            messagebox.showerror(
                "❌ Error",
                f"No se pudo conectar con {camera['name']}"
            )
    
    def toggle_camera_on(self):
        """Activar cámara"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Selecciona una cámara")
            return
        
        idx = int(selection[0])
        self.cameras[idx]['enabled'] = True
        self.save_cameras()
        self.refresh_tree()
        messagebox.showinfo("Éxito", f"✅ {self.cameras[idx]['name']} activada")
    
    def toggle_camera_off(self):
        """Desactivar cámara"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Advertencia", "Selecciona una cámara")
            return
        
        idx = int(selection[0])
        self.cameras[idx]['enabled'] = False
        self.save_cameras()
        self.refresh_tree()
        messagebox.showinfo("Éxito", f"⚪ {self.cameras[idx]['name']} desactivada")
    
    def start_monitoring(self):
        """Iniciar monitoreo"""
        if len(self.cameras) == 0:
            messagebox.showwarning("Advertencia", "Agrega al menos una cámara")
            return
        
        enabled = [c for c in self.cameras if c.get('enabled', True)]
        if len(enabled) == 0:
            messagebox.showwarning("Advertencia", "No hay cámaras activas")
            return
        
        self.save_cameras()
        self.selected_cameras = self.cameras
        self.window.quit()
        self.window.destroy()
    
    def get_cameras(self):
        """Retornar cámaras"""
        return self.selected_cameras


class CameraFormWindow:
    """Formulario para agregar/editar"""
    
    def __init__(self, parent, mode='add', camera=None, index=None, on_save_callback=None):
        self.parent = parent
        self.mode = mode
        self.camera = camera
        self.index = index
        self.on_save_callback = on_save_callback
        
        self.window = tk.Toplevel(parent.window)
        self.window.title("➕ Agregar" if mode == 'add' else "✏️ Editar")
        self.window.geometry("500x650")
        self.window.configure(bg='#2d2d2d')
        self.window.resizable(False, False)
        
        self.window.transient(parent.window)
        self.window.grab_set()
        
        self._create_form()
    
    def _create_form(self):
        """Crear formulario"""
        header = tk.Frame(self.window, bg='#3d3d3d', height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        title = "➕ Nueva Cámara" if self.mode == 'add' else "✏️ Editar"
        tk.Label(
            header,
            text=title,
            font=("Arial", 18, "bold"),
            bg='#3d3d3d',
            fg='white'
        ).pack(pady=15)
        
        form_frame = tk.Frame(self.window, bg='#2d2d2d')
        form_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        defaults = self.camera if self.camera else {
            'name': '',
            'location': '',
            'source': '',
            'signal': 'WiFi',
            'type': 'local',
            'enabled': True
        }
        
        self.entries = {}
        
        # Nombre
        self._create_field(form_frame, "📝 Nombre:", 'name', defaults['name'],
                          "Ejemplo: droidCam, Celular Sala")
        
        # Ubicación
        self._create_field(form_frame, "📍 Ubicación:", 'location', defaults['location'],
                          "Ejemplo: Monitor, Sala, Cocina")
        
        # Source
        self._create_field(form_frame, "🌐 IP/URL o Índice:", 'source', defaults['source'],
                          "Ejemplos: 0, 1, http://192.168.1.100:8080/video")
        
        # Ayuda para DroidCam
        help_label = tk.Label(
            form_frame,
            text="💡 Para DroidCam: usa 1 (si está conectado con el cliente)",
            font=("Arial", 9, "italic"),
            bg='#2d2d2d',
            fg='#FFD700',
            anchor='w'
        )
        help_label.pack(fill=tk.X, pady=5)
        
        # Señal
        tk.Label(
            form_frame,
            text="📡 Tipo de Señal:",
            font=("Arial", 11, "bold"),
            bg='#2d2d2d',
            fg='white',
            anchor='w'
        ).pack(fill=tk.X, pady=(15, 5))
        
        self.signal_var = tk.StringVar(value=defaults['signal'])
        signal_combo = ttk.Combobox(
            form_frame,
            textvariable=self.signal_var,
            values=['WiFi', '5G', '4G', 'PoE', 'Ethernet'],
            state='readonly',
            font=("Arial", 11)
        )
        signal_combo.pack(fill=tk.X)
        self.entries['signal'] = self.signal_var
        
        # Tipo
        tk.Label(
            form_frame,
            text="🔧 Tipo de Conexión:",
            font=("Arial", 11, "bold"),
            bg='#2d2d2d',
            fg='white',
            anchor='w'
        ).pack(fill=tk.X, pady=(15, 5))
        
        self.type_var = tk.StringVar(value=defaults['type'])
        type_combo = ttk.Combobox(
            form_frame,
            textvariable=self.type_var,
            values=['local', 'zerotier', 'ip_camera'],
            state='readonly',
            font=("Arial", 11)
        )
        type_combo.pack(fill=tk.X)
        self.entries['type'] = self.type_var
        
        # Activa
        self.enabled_var = tk.BooleanVar(value=defaults.get('enabled', True))
        tk.Checkbutton(
            form_frame,
            text="✅ Cámara activa",
            variable=self.enabled_var,
            font=("Arial", 11, "bold"),
            bg='#2d2d2d',
            fg='white',
            selectcolor='#1a1a1a',
            activebackground='#2d2d2d',
            activeforeground='white'
        ).pack(anchor='w', pady=15)
        self.entries['enabled'] = self.enabled_var
        
        # Botones
        button_frame = tk.Frame(self.window, bg='#2d2d2d')
        button_frame.pack(fill=tk.X, padx=30, pady=20)
        
        tk.Button(
            button_frame,
            text="✅ GUARDAR",
            font=("Arial", 12, "bold"),
            bg='#4CAF50',
            fg='white',
            cursor='hand2',
            command=self.save,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        tk.Button(
            button_frame,
            text="❌ CANCELAR",
            font=("Arial", 12, "bold"),
            bg='#f44336',
            fg='white',
            cursor='hand2',
            command=self.window.destroy,
            width=15
        ).pack(side=tk.RIGHT, padx=5)
    
    def _create_field(self, parent, label, key, default, placeholder):
        """Crear campo"""
        tk.Label(
            parent,
            text=label,
            font=("Arial", 11, "bold"),
            bg='#2d2d2d',
            fg='white',
            anchor='w'
        ).pack(fill=tk.X, pady=(15, 5))
        
        entry = tk.Entry(
            parent,
            font=("Arial", 11),
            bg='#1a1a1a',
            fg='white',
            insertbackground='white'
        )
        entry.insert(0, default)
        entry.pack(fill=tk.X)
        
        tk.Label(
            parent,
            text=placeholder,
            font=("Arial", 9, "italic"),
            bg='#2d2d2d',
            fg='#888888',
            anchor='w'
        ).pack(fill=tk.X)
        
        self.entries[key] = entry
    
    def save(self):
        """Guardar"""
        camera_data = {
            'name': self.entries['name'].get().strip(),
            'location': self.entries['location'].get().strip(),
            'source': self.entries['source'].get().strip(),
            'signal': self.entries['signal'].get(),
            'type': self.entries['type'].get(),
            'enabled': self.entries['enabled'].get()
        }
        
        if not camera_data['name']:
            messagebox.showerror("Error", "El nombre es obligatorio")
            return
        
        if not camera_data['location']:
            messagebox.showerror("Error", "La ubicación es obligatoria")
            return
        
        if not camera_data['source']:
            messagebox.showerror("Error", "La IP/URL es obligatoria")
            return
        
        if self.mode == 'add':
            self.parent.cameras.append(camera_data)
            msg = "Cámara agregada"
        else:
            self.parent.cameras[self.index] = camera_data
            msg = "Cámara actualizada"
        
        self.parent.save_cameras()
        self.parent.refresh_tree()
        
        messagebox.showinfo("Éxito", msg)
        self.window.destroy()
        
        if self.on_save_callback:
            self.on_save_callback()