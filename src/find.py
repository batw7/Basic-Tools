import os
import re
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import json
from collections import defaultdict
import hashlib
import pyperclip
import webbrowser
import requests

class ModernTriggerFinder:
    def __init__(self, root):
        self.root = root
        self.root.title("Neverours - Trigger Finder")
        self.root.geometry("1400x800")
        self.root.configure(bg="#0d1117")
        self.root.minsize(1200, 700)
        
        # Görev çubuğunda görünmesi için overrideredirect kaldırıldı
        # Normal Windows pencere kontrolleri kullanılacak
        
        # Değişkenler
        self.selected_folder = tk.StringVar()
        self.triggers = []
        self.filtered_triggers = []
        self.anticheat_triggers = set()
        self.protected_triggers = set()
        self.unique_triggers = set()
        self.webhooks = []
        self.working_webhooks = []
        self.anticheat_systems = []
        self.skipped_folders = 0  # Atlanan klasör sayacı
        
        # Gelişmiş Anti-cheat pattern'leri
        self.anticheat_patterns = [
            r'shared_script.*atrigger', r'atrigger.*shared_script',
            r'rate.*limit', r'ratelimit', r'getplayerlastmsg', r'anti.*spam',
            r'distance.*check', r'getdistance', r'#distance',
            r'anti.*finder', r'finder.*protection', r'dump.*protection',
            r'anti.*cheat', r'cheat.*protection', r'ac.*detection',
            r'macho.*menu', r'neverlua', r'lynx', r'redengine'
        ]
        
        # Webhook pattern'leri
        self.webhook_patterns = [
            r'https://discord\.com/api/webhooks/[^\s"\']+',
            r'https://discordapp\.com/api/webhooks/[^\s"\']+'
        ]
        
        # Risk seviyeleri
        self.risk_levels = {
            "LOW": "🟢 Düşük",
            "MEDIUM": "🟡 Orta", 
            "HIGH": "🔴 Yüksek",
            "CRITICAL": "💀 Kritik"
        }
        
        self.setup_styles()
        self.setup_title_bar()
        self.setup_ui()
        
        # Görev çubuğunda görünmesi için
        self.root.attributes('-topmost', False)
    
    def setup_title_bar(self):
        # Modern header bar (görev çubuğunda görünmesi için overrideredirect kaldırıldı)
        header_frame = tk.Frame(self.root, bg="#1a0000", height=50)
        header_frame.pack(fill=tk.X, padx=0, pady=0)
        header_frame.pack_propagate(False)
        
        # Title
        title_label = tk.Label(header_frame, 
                              text="Neverours | Trigger Finder", 
                              bg="#1a0000",
                              fg="#ffffff",
                              font=('Segoe UI', 14, 'bold'))
        title_label.pack(side=tk.LEFT, padx=15, pady=12)
    
    def setup_styles(self):
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Modern Dark Theme - GitHub Style
        self.style.configure("TFrame", background="#0d1117")
        self.style.configure("TLabelframe", background="#0d1117", foreground="#c9d1d9")
        self.style.configure("TLabelframe.Label", background="#0d1117", foreground="#c9d1d9", font=('Segoe UI', 9, 'bold'))
        
        self.style.configure("Modern.TButton", 
                            background="#21262d", 
                            foreground="#c9d1d9",
                            borderwidth=1,
                            focuscolor="#1f6feb",
                            font=('Segoe UI', 8),
                            padding=(12, 6))
        
        self.style.map("Modern.TButton",
                      background=[('active', "#1f6feb"),
                                 ('pressed', "#005a9e")])
        
        self.style.configure("TLabel", 
                            background="#0d1117",
                            foreground="#c9d1d9",
                            font=('Segoe UI', 8))
        
        self.style.configure("Modern.TEntry",
                            fieldbackground="#21262d",
                            foreground="#c9d1d9",
                            insertcolor="#c9d1d9",
                            borderwidth=1,
                            relief="solid")
        
        self.style.configure("Modern.TCombobox",
                            fieldbackground="#21262d",
                            background="#21262d",
                            foreground="#c9d1d9",
                            borderwidth=1,
                            relief="solid")
        
        self.style.configure("Modern.Vertical.TScrollbar",
                            background="#21262d",
                            arrowcolor="#c9d1d9",
                            troughcolor="#0d1117")
        
        # Treeview styling
        self.style.configure("Modern.Treeview",
                            background="#21262d",
                            foreground="#c9d1d9",
                            fieldbackground="#21262d",
                            borderwidth=0,
                            font=('Segoe UI', 8))
        
        self.style.configure("Modern.Treeview.Heading",
                            background="#1f6feb",
                            foreground="#ffffff",
                            borderwidth=0,
                            font=('Segoe UI', 8, 'bold'))
        
        self.style.map("Modern.Treeview",
                      background=[('selected', '#1f6feb')])
    
    def setup_ui(self):
        # Main container
        main_container = ttk.Frame(self.root, style="TFrame")
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header with stats - Kompakt
        header_frame = tk.Frame(main_container, bg="#0d1117")
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Quick actions - Daha kompakt butonlar
        actions_frame = tk.Frame(header_frame, bg="#0d1117")
        actions_frame.pack(side=tk.LEFT)
        
        btn_style = {
            'bg': '#21262d',
            'fg': '#c9d1d9',
            'activebackground': '#1f6feb',
            'activeforeground': '#ffffff',
            'font': ('Segoe UI', 9),
            'relief': tk.FLAT,
            'bd': 0,
            'padx': 12,
            'pady': 6,
            'cursor': 'hand2'
        }
        
        tk.Button(actions_frame, text="🌐 Webhook'lar", command=self.show_webhooks, **btn_style).pack(side=tk.LEFT, padx=(0, 5))
        tk.Button(actions_frame, text="📊 İstatistikler", command=self.show_stats, **btn_style).pack(side=tk.LEFT, padx=(0, 5))
        tk.Button(actions_frame, text="🛡️ Anti-Cheat", command=self.show_anticheat_systems, **btn_style).pack(side=tk.LEFT, padx=(0, 5))
        
        # Stats - Daha görünür
        self.stats_var = tk.StringVar(value="🔍 Hazır")
        stats_label = tk.Label(header_frame, 
                              textvariable=self.stats_var,
                              bg="#0d1117",
                              fg="#c9d1d9",
                              font=('Segoe UI', 10, 'bold'))
        stats_label.pack(side=tk.RIGHT, padx=10)
        
        # Content area
        content_frame = ttk.Frame(main_container, style="TFrame")
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left panel - Controls - Daha kompakt
        left_panel = tk.Frame(content_frame, bg="#0d1117", width=280)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_panel.pack_propagate(False)
        
        # Folder selection - Kompakt
        folder_frame = tk.LabelFrame(left_panel, text="📁 Klasör", bg="#0d1117", fg="#c9d1d9", 
                                     font=('Segoe UI', 9, 'bold'), relief=tk.FLAT, bd=1)
        folder_frame.pack(fill=tk.X, pady=(0, 8))
        
        folder_entry = tk.Entry(folder_frame, textvariable=self.selected_folder, 
                                bg="#21262d", fg="#c9d1d9", insertbackground="#c9d1d9",
                                font=('Consolas', 8), relief=tk.FLAT, bd=0)
        folder_entry.pack(fill=tk.X, padx=8, pady=6, ipady=4)
        
        tk.Button(folder_frame, text="📂 Seç", command=self.browse_folder,
                 bg="#1f6feb", fg="#ffffff", activebackground="#005a9e",
                 font=('Segoe UI', 9), relief=tk.FLAT, cursor='hand2').pack(fill=tk.X, padx=8, pady=(0, 6))
        
        # Scan controls - Kompakt
        scan_frame = tk.LabelFrame(left_panel, text="⚡ İşlemler", bg="#0d1117", fg="#c9d1d9",
                                  font=('Segoe UI', 9, 'bold'), relief=tk.FLAT, bd=1)
        scan_frame.pack(fill=tk.X, pady=(0, 8))
        
        scan_btn_style = {
            'bg': '#1f6feb',
            'fg': '#ffffff',
            'activebackground': '#005a9e',
            'activeforeground': '#ffffff',
            'font': ('Segoe UI', 9, 'bold'),
            'relief': tk.FLAT,
            'cursor': 'hand2',
            'pady': 8
        }
        
        tk.Button(scan_frame, text="🔍 Tara", command=self.start_scan, **scan_btn_style).pack(fill=tk.X, padx=8, pady=6)
        tk.Button(scan_frame, text="🧹 Temizle", command=self.clear_results,
                 bg="#dc143c", fg="#ffffff", activebackground="#a00000",
                 font=('Segoe UI', 9), relief=tk.FLAT, cursor='hand2').pack(fill=tk.X, padx=8, pady=2)
        tk.Button(scan_frame, text="💾 Kaydet", command=self.save_triggers,
                 bg="#228b22", fg="#ffffff", activebackground="#32a832",
                 font=('Segoe UI', 9), relief=tk.FLAT, cursor='hand2').pack(fill=tk.X, padx=8, pady=2)
        
        # Filters - Kompakt
        filter_frame = tk.LabelFrame(left_panel, text="🔍 Filtreler", bg="#0d1117", fg="#c9d1d9",
                                    font=('Segoe UI', 9, 'bold'), relief=tk.FLAT, bd=1)
        filter_frame.pack(fill=tk.X)
        
        # Search
        tk.Label(filter_frame, text="Ara:", bg="#0d1117", fg="#c9d1d9", 
                font=('Segoe UI', 8)).pack(anchor=tk.W, padx=8, pady=(8, 4))
        self.filter_var = tk.StringVar()
        self.filter_var.trace('w', self.filter_triggers)
        tk.Entry(filter_frame, textvariable=self.filter_var,
                bg="#21262d", fg="#c9d1d9", insertbackground="#c9d1d9",
                font=('Consolas', 8), relief=tk.FLAT, bd=0).pack(fill=tk.X, padx=8, pady=(0, 8), ipady=4)
        
        # Type filter - Kompakt ve görünür
        tk.Label(filter_frame, text="Tür:", bg="#0d1117", fg="#c9d1d9",
                font=('Segoe UI', 8)).pack(anchor=tk.W, padx=8, pady=(4, 4))
        self.type_filter_var = tk.StringVar(value="all")
        type_frame = tk.Frame(filter_frame, bg="#0d1117")
        type_frame.pack(fill=tk.X, padx=8, pady=(0, 8))
        
        # Radio button'lar - Daha görünür
        rb_style = {
            'bg': '#0d1117',
            'fg': '#c9d1d9',
            'selectcolor': '#1f6feb',
            'activebackground': '#0d1117',
            'activeforeground': '#c9d1d9',
            'font': ('Segoe UI', 9),
            'cursor': 'hand2'
        }
        
        tk.Radiobutton(type_frame, text="Tümü", variable=self.type_filter_var, value="all", 
                       command=self.filter_triggers, **rb_style).pack(side=tk.LEFT)
        tk.Radiobutton(type_frame, text="Client", variable=self.type_filter_var, value="client", 
                       command=self.filter_triggers, **rb_style).pack(side=tk.LEFT, padx=(12, 0))
        tk.Radiobutton(type_frame, text="Server", variable=self.type_filter_var, value="server", 
                       command=self.filter_triggers, **rb_style).pack(side=tk.LEFT, padx=(12, 0))
        
        # Risk filter - Kompakt
        tk.Label(filter_frame, text="Risk:", bg="#0d1117", fg="#c9d1d9",
                font=('Segoe UI', 8)).pack(anchor=tk.W, padx=8, pady=(4, 4))
        self.risk_filter_var = tk.StringVar(value="Tümü")
        risk_combo = ttk.Combobox(filter_frame, textvariable=self.risk_filter_var, 
                                 values=["Tümü", "Düşük", "Orta", "Yüksek", "Kritik"], 
                                 state="readonly", style="Modern.TCombobox", width=20)
        risk_combo.pack(fill=tk.X, padx=8, pady=(0, 10))
        risk_combo.bind('<<ComboboxSelected>>', self.filter_triggers)
        
        # Right panel - Content
        right_panel = ttk.Frame(content_frame, style="TFrame")
        right_panel.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Top section - Trigger list
        trigger_frame = ttk.LabelFrame(right_panel, text="📋 Bulunan Trigger'lar", style="TLabelframe")
        trigger_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Treeview with modern style
        columns = ("risk", "type", "trigger", "file", "copy")
        self.tree = ttk.Treeview(trigger_frame, columns=columns, show="headings", style="Modern.Treeview", height=12)
        
        # Configure columns
        self.tree.heading("risk", text="Risk")
        self.tree.heading("type", text="Tür")
        self.tree.heading("trigger", text="Trigger")
        self.tree.heading("file", text="Dosya")
        self.tree.heading("copy", text="")
        
        self.tree.column("risk", width=70, anchor=tk.CENTER)
        self.tree.column("type", width=100, anchor=tk.CENTER)
        self.tree.column("trigger", width=280)
        self.tree.column("file", width=230)
        self.tree.column("copy", width=50, anchor=tk.CENTER)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(trigger_frame, orient=tk.VERTICAL, command=self.tree.yview, style="Modern.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bottom section - Details (height parametresi kaldırıldı)
        bottom_frame = ttk.Frame(right_panel, style="TFrame")
        bottom_frame.pack(fill=tk.BOTH, expand=True)
        
        # Trigger details
        detail_frame = ttk.LabelFrame(bottom_frame, text="📝 Trigger Detayları", style="TLabelframe")
        detail_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 8))
        
        self.detail_text = scrolledtext.ScrolledText(detail_frame, 
                                                   bg="#21262d", 
                                                   fg="#c9d1d9",
                                                   insertbackground="#c9d1d9",
                                                   font=('Consolas', 9),
                                                   wrap=tk.WORD)
        self.detail_text.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        # Protection analysis
        protection_frame = ttk.LabelFrame(bottom_frame, text="🛡️ Koruma Analizi", style="TLabelframe")
        protection_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        self.protection_text = scrolledtext.ScrolledText(protection_frame, 
                                                       bg="#21262d", 
                                                       fg="#c9d1d9",
                                                       insertbackground="#c9d1d9",
                                                       font=('Consolas', 9),
                                                       wrap=tk.WORD)
        self.protection_text.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        # Event bindings
        self.tree.bind('<<TreeviewSelect>>', self.on_tree_select)
        self.tree.bind('<Button-1>', self.on_tree_click)
    
    def browse_folder(self):
        folder = filedialog.askdirectory(title="FiveM Resources Klasörünü Seçin")
        if folder:
            self.selected_folder.set(folder)
    
    def start_scan(self):
        folder = self.selected_folder.get()
        if not folder or not os.path.isdir(folder):
            messagebox.showerror("Hata", "Lütfen geçerli bir FiveM resources klasörü seçin!")
            return
        
        self.stats_var.set("🔍 Taranıyor...")
        self.detail_text.delete(1.0, tk.END)
        self.detail_text.insert(tk.END, "⏳ Tarama başlatıldı...\n")
        
        threading.Thread(target=self.scan_folder, args=(folder,), daemon=True).start()
    
    def is_qbcore_script(self, file_path, base_folder):
        """QBCore veya qb- scripti kontrolü - Bu scriptlerin trigger'ları atlanır"""
        try:
            # Normalize path separators (Windows/Linux uyumluluğu)
            file_path_normalized = os.path.normpath(file_path).replace('\\', '/')
            base_folder_normalized = os.path.normpath(base_folder).replace('\\', '/')
            
            # Relative path hesapla
            try:
                relative_path = os.path.relpath(file_path_normalized, base_folder_normalized).replace('\\', '/')
            except ValueError:
                # Farklı drive'larda ise mutlak path kullan
                if file_path_normalized.lower().startswith(base_folder_normalized.lower()):
                    relative_path = file_path_normalized[len(base_folder_normalized):].lstrip('/')
                else:
                    # Tam path'i kontrol et
                    relative_path = file_path_normalized.replace('\\', '/')
            
            # Path parts'i al (boş string'leri filtrele)
            path_parts = [p for p in relative_path.split('/') if p and p != '.']
            
            if not path_parts:
                return False
            
            # İlk klasör adını kontrol et (resource klasörü)
            first_folder = path_parts[0].lower().strip()
            
            # qb- ile başlayan TÜM klasörler (en önemli kontrol)
            if first_folder.startswith('qb-'):
                return True
            
            # QBCore ana klasörleri (tüm varyasyonlar)
            qbcore_folders = [
                'qb-core', 'qbcore', 'qb_core',
                'qb-coreframework', 'qbcoreframework', 'qb_coreframework',
                'qb-framework', 'qbframework', 'qb_framework',
                'qbcore-framework', 'qbcoreframework',
                'qb-base', 'qbbase', 'qb_base'
            ]
            
            if first_folder in qbcore_folders:
                return True
            
            # Dosya yolunun tamamında qb-core veya qbcore kontrolü
            relative_lower = relative_path.lower()
            if 'qb-core' in relative_lower or 'qbcore' in relative_lower:
                # İlk klasörde qb-core veya qbcore geçiyorsa
                if 'qb-core' in first_folder or 'qbcore' in first_folder:
                    return True
            
            # Ekstra kontrol: İlk 3 klasörü kontrol et (nested klasörler için)
            for part in path_parts[:3]:
                part_lower = part.lower().strip()
                if part_lower.startswith('qb-') or part_lower in qbcore_folders:
                    return True
            
            # Son kontrol: Dosya yolunda qb- pattern'i var mı?
            for part in path_parts:
                if 'qb-' in part.lower() and part.lower().index('qb-') == 0:
                    return True
            
            return False
        except Exception:
            # Hata durumunda güvenli tarafta kal (tara)
            return False
    
    def scan_folder(self, folder):
        self.triggers = []
        self.unique_triggers = set()
        self.anticheat_triggers.clear()
        self.protected_triggers.clear()
        self.webhooks = []
        self.working_webhooks = []
        self.anticheat_systems = []
        self.skipped_folders = 0
        
        total_files = 0
        scanned_files = 0
        
        # Sadece .lua dosyalarını say (QBCore hariç)
        for root, dirs, files in os.walk(folder):
            for file in files:
                if file.endswith('.lua'):
                    file_path = os.path.join(root, file)
                    # QBCore scriptlerini saymadan atla
                    if not self.is_qbcore_script(file_path, folder):
                        total_files += 1
        
        # Sadece .lua dosyalarını tara (QBCore hariç)
        for root, dirs, files in os.walk(folder):
            # QBCore klasörlerini dirs listesinden çıkar (alt klasörlere girmesin)
            dirs_to_remove = []
            for dir_name in dirs:
                dir_name_lower = dir_name.lower()
                # qb- ile başlayan veya QBCore klasörleri
                if (dir_name_lower.startswith('qb-') or 
                    dir_name_lower in ['qb-core', 'qbcore', 'qb_core', 
                                      'qb-coreframework', 'qbcoreframework',
                                      'qb-framework', 'qbframework']):
                    dirs_to_remove.append(dir_name)
            
            # QBCore klasörlerini kaldır (os.walk bu klasörlere girmeyecek)
            for dir_name in dirs_to_remove:
                dirs.remove(dir_name)
                self.skipped_folders += 1
            
            for file in files:
                if file.endswith('.lua'):
                    file_path = os.path.join(root, file)
                    
                    # QBCore ve qb- scriptlerini atla (ekstra kontrol)
                    if self.is_qbcore_script(file_path, folder):
                        self.skipped_folders += 1
                        continue
                    
                    # FXManifest kontrolü (QBCore'dan değilse)
                    if file.lower() in ['fxmanifest.lua', '__resource.lua', 'manifest.lua']:
                        # FXManifest'i de QBCore kontrolünden geçir
                        if not self.is_qbcore_script(file_path, folder):
                            self.scan_fxmanifest(file_path)
                            self.scan_anticheat_systems(file_path)
                    
                    # scan_file içinde de kontrol var ama ekstra güvenlik için burada da kontrol
                    if not self.is_qbcore_script(file_path, folder):
                        self.scan_file(file_path)
                        scanned_files += 1
                        progress = (scanned_files / total_files) * 100 if total_files > 0 else 0
                        self.root.after(0, self.update_progress, scanned_files, total_files, progress)
        
        # Webhook'ları test et
        self.test_webhooks()
        
        self.root.after(0, self.scan_complete)
    
    def scan_fxmanifest(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read().lower()
                if 'shared_script' in content and 'atrigger' in content:
                    relative_path = os.path.relpath(file_path, self.selected_folder.get())
                    self.anticheat_triggers.add(f"FXManifest: {relative_path}")
        except:
            pass
    
    def scan_anticheat_systems(self, file_path):
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
                # Electron AC
                if "electron-services.com" in content or "Electron Services" in content or "The most advanced fiveM anticheat" in content:
                    self.anticheat_systems.append("🛡️ Electron AC")
                
                # FiveGuard
                if "obfuscated" in content.lower():
                    self.anticheat_systems.append("🛡️ FiveGuard")
                
                # WaveShield
                if "waveshield.js" in content.lower():
                    self.anticheat_systems.append("🛡️ WaveShield")
                
                # FiniAC
                resource_name = os.path.basename(os.path.dirname(file_path))
                if "finiac" in resource_name.lower():
                    self.anticheat_systems.append("🛡️ FiniAC")
                    
        except:
            pass
    
    def scan_file(self, file_path):
        try:
            # QBCore kontrolü - ekstra güvenlik
            if hasattr(self, 'selected_folder') and self.selected_folder.get():
                if self.is_qbcore_script(file_path, self.selected_folder.get()):
                    return  # QBCore scripti, atla
            
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                
                protection_info = self.check_protections(content, file_path)
                self.scan_webhooks_in_content(content, file_path)
                
                patterns = [
                    (r'TriggerEvent\s*\(\s*[\'"]([^\'"]+)[\'"]', "🎮 TriggerEvent"),
                    (r'TriggerServerEvent\s*\(\s*[\'"]([^\'"]+)[\'"]', "🖥️ TriggerServerEvent"),
                    (r'emit\s*\(\s*[\'"]([^\'"]+)[\'"]', "📡 Emit"),
                    (r'RegisterNetEvent\s*\(\s*[\'"]([^\'"]+)[\'"]', "📝 RegisterNetEvent"),
                    (r'AddEventHandler\s*\(\s*[\'"]([^\'"]+)[\'"]', "🎯 AddEventHandler")
                ]
                
                for pattern, trigger_type in patterns:
                    matches = re.finditer(pattern, content)
                    for match in matches:
                        trigger_name = match.group(1)
                        line_number = content[:match.start()].count('\n') + 1
                        
                        trigger_hash = hashlib.md5(f"{trigger_name}_{file_path}_{line_number}".encode()).hexdigest()
                        if trigger_hash in self.unique_triggers:
                            continue
                        self.unique_triggers.add(trigger_hash)
                        
                        relative_path = os.path.relpath(file_path, self.selected_folder.get())
                        risk_level = self.determine_risk_level(trigger_name, content, file_path, protection_info)
                        
                        self.triggers.append({
                            'type': trigger_type,
                            'name': trigger_name,
                            'file': relative_path,
                            'line': line_number,
                            'full_path': file_path,
                            'risk': risk_level,
                            'hash': trigger_hash,
                            'protection_info': protection_info
                        })
        except:
            pass
    
    def test_webhooks(self):
        """Webhook'ları test et ve çalışanları kaydet"""
        for webhook in self.webhooks:
            try:
                response = requests.post(
                    webhook['url'],
                    json={
                        "content": "🔒 NeverLua Protected - Webhook Test",
                        "username": "NeverLua Security"
                    },
                    timeout=5
                )
                if response.status_code in [200, 204]:
                    self.working_webhooks.append(webhook)
            except:
                continue
    
    def check_protections(self, content, file_path):
        protections = []
        content_lower = content.lower()
        
        if 'atrigger' in content_lower:
            protections.append("Atrigger Koruması")
        
        rate_patterns = [r'rate.*limit', r'ratelimit', r'getplayerlastmsg']
        for pattern in rate_patterns:
            if re.search(pattern, content_lower):
                protections.append("Rate Limit Koruması")
                break
        
        if any(keyword in content_lower for keyword in ['distance', '#distance', 'getdistance']):
            protections.append("Distance Kontrolü")
        
        antifinder_patterns = [r'anti.*finder', r'finder.*protection']
        for pattern in antifinder_patterns:
            if re.search(pattern, content_lower):
                protections.append("Anti-Finder Koruması")
                break
        
        for pattern in self.anticheat_patterns:
            if re.search(pattern, content_lower, re.IGNORECASE):
                relative_path = os.path.relpath(file_path, self.selected_folder.get())
                self.anticheat_triggers.add(relative_path)
                protections.append("Anti-Cheat Sistemi")
                break
        
        return protections
    
    def scan_webhooks_in_content(self, content, file_path):
        # QBCore kontrolü - webhook'ları da QBCore'dan filtrele
        if hasattr(self, 'selected_folder') and self.selected_folder.get():
            if self.is_qbcore_script(file_path, self.selected_folder.get()):
                return  # QBCore scripti, webhook'ları da atla
        
        for pattern in self.webhook_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                webhook_url = match.group(0)
                line_number = content[:match.start()].count('\n') + 1
                relative_path = os.path.relpath(file_path, self.selected_folder.get())
                
                self.webhooks.append({
                    'url': webhook_url,
                    'file': relative_path,
                    'line': line_number,
                    'full_path': file_path
                })
    
    def determine_risk_level(self, trigger_name, content, file_path, protection_info):
        risk_score = 0
        
        high_risk_keywords = ['money', 'cash', 'bank', 'give', 'add', 'weapon', 'item', 'admin', 'godmode', 'noclip']
        medium_risk_keywords = ['menu', 'ui', 'open', 'show', 'toggle', 'vehicle', 'car', 'spawn']
        
        trigger_lower = trigger_name.lower()
        
        for keyword in high_risk_keywords:
            if keyword in trigger_lower:
                risk_score += 3
        
        for keyword in medium_risk_keywords:
            if keyword in trigger_lower:
                risk_score += 1
        
        if protection_info:
            risk_score += len(protection_info) * 2
        
        if 'fxmanifest' in file_path.lower() and 'atrigger' in content.lower():
            risk_score += 4
        
        if risk_score >= 6:
            return "CRITICAL"
        elif risk_score >= 4:
            return "HIGH"
        elif risk_score >= 2:
            return "MEDIUM"
        else:
            return "LOW"
    
    def update_progress(self, scanned, total, progress):
        self.stats_var.set(f"🔍 {scanned}/{total} dosya taranıyor... (%{progress:.1f})")
    
    def scan_complete(self):
        # Tüm trigger'ları göster
        self.filtered_triggers = self.triggers.copy()
        self.update_treeview()
        
        total_triggers = len(self.triggers)
        critical_count = len([t for t in self.triggers if t['risk'] == 'CRITICAL'])
        high_count = len([t for t in self.triggers if t['risk'] == 'HIGH'])
        anticheat_count = len(self.anticheat_triggers)
        webhook_count = len(self.working_webhooks)
        
        stats_text = f"✅ {total_triggers} trigger | 🚨 {critical_count} Kritik | ⚠️ {high_count} Yüksek | 🛡️ {anticheat_count} Koruma | 🌐 {webhook_count} Webhook"
        
        if self.anticheat_systems:
            stats_text += f" | 🔍 {len(self.anticheat_systems)} Anti-Cheat"
        
        
        self.stats_var.set(stats_text)
        
        self.update_protection_info()
        
        skip_info = f"\n• {self.skipped_folders} QBCore/qb- dosyası atlandı" if self.skipped_folders > 0 else ""
        
        messagebox.showinfo("Tarama Tamamlandı", 
                           f"Tarama tamamlandı!\n\n"
                           f"• {total_triggers} trigger bulundu\n"
                           f"• {len(self.working_webhooks)} çalışan webhook tespit edildi\n"
                           f"• {anticheat_count} korumalı dosya bulundu\n"
                           f"• {len(self.anticheat_systems)} anti-cheat sistemi tespit edildi{skip_info}")
    
    def update_protection_info(self):
        self.protection_text.delete(1.0, tk.END)
        
        if self.anticheat_triggers:
            self.protection_text.insert(tk.END, "🚨 KORUMA TESPİT EDİLDİ!\n\n")
            self.protection_text.insert(tk.END, f"🛡️ {len(self.anticheat_triggers)} dosyada koruma mevcut\n")
            self.protection_text.insert(tk.END, "⚠️ Dikkatli olun!\n")
        else:
            self.protection_text.insert(tk.END, "✅ Koruma tespit edilmedi\n")
            self.protection_text.insert(tk.END, "🔓 Güvenli ortam\n")
    
    def filter_triggers(self, *args):
        filter_text = self.filter_var.get().lower()
        type_filter = self.type_filter_var.get()
        risk_filter = self.risk_filter_var.get()
        
        self.filtered_triggers = []
        
        for trigger in self.triggers:
            # Type filter - "all" durumunda tüm trigger'lar geçer
            if type_filter == "client":
                # Sadece client-side trigger'lar (TriggerEvent)
                if "TriggerEvent" not in trigger['type'] and "Emit" not in trigger['type']:
                    continue
            elif type_filter == "server":
                # Sadece server-side trigger'lar (TriggerServerEvent)
                if "TriggerServerEvent" not in trigger['type'] and "RegisterNetEvent" not in trigger['type'] and "AddEventHandler" not in trigger['type']:
                    continue
            # type_filter == "all" durumunda hiçbir filtreleme yapma
            
            # Risk filter
            risk_map = {"Düşük": "LOW", "Orta": "MEDIUM", "Yüksek": "HIGH", "Kritik": "CRITICAL"}
            if risk_filter != "Tümü" and risk_map.get(risk_filter) != trigger['risk']:
                continue
            
            # Text filter
            if filter_text and (filter_text not in trigger['name'].lower() and 
                              filter_text not in trigger['file'].lower() and
                              filter_text not in trigger['type'].lower()):
                continue
            
            self.filtered_triggers.append(trigger)
        
        self.update_treeview()
    
    def update_treeview(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        for trigger in self.filtered_triggers:
            risk_icon = ""
            if trigger['risk'] == "CRITICAL":
                risk_icon = "💀"
            elif trigger['risk'] == "HIGH":
                risk_icon = "🔴"
            elif trigger['risk'] == "MEDIUM":
                risk_icon = "🟡"
            else:
                risk_icon = "🟢"
            
            self.tree.insert("", tk.END, values=(
                f"{risk_icon}",
                trigger['type'],
                trigger['name'],
                trigger['file'],
                "📋"
            ), tags=(trigger['name'],))
    
    def on_tree_select(self, event):
        selection = self.tree.selection()
        if not selection:
            return
        
        item = self.tree.item(selection[0])
        values = item['values']
        
        if hasattr(self, 'last_click_column') and self.last_click_column == "#5":
            self.last_click_column = None
            return
        
        selected_trigger = None
        for trigger in self.filtered_triggers:
            if (trigger['type'] == values[1] and 
                trigger['name'] == values[2] and 
                trigger['file'] == values[3]):
                selected_trigger = trigger
                break
        
        if selected_trigger:
            self.show_trigger_details(selected_trigger)
            self.show_protection_details(selected_trigger)
    
    def on_tree_click(self, event):
        region = self.tree.identify_region(event.x, event.y)
        if region == "cell":
            column = self.tree.identify_column(event.x)
            self.last_click_column = column
            
            if column == "#5":
                item = self.tree.identify_row(event.y)
                if item:
                    self.copy_trigger_code(item)
    
    def copy_trigger_code(self, item):
        item_data = self.tree.item(item)
        values = item_data['values']
        
        selected_trigger = None
        for trigger in self.filtered_triggers:
            if (trigger['type'] == values[1] and 
                trigger['name'] == values[2] and 
                trigger['file'] == values[3]):
                selected_trigger = trigger
                break
        
        if selected_trigger:
            script_name = self.extract_script_name(selected_trigger['file'])
            trigger_name = selected_trigger['name']
            trigger_type = selected_trigger['type']
            
            if "TriggerServerEvent" in trigger_type:
                code = f'MachoInjectResource("{script_name}",[[\n   TriggerServerEvent("{trigger_name}")\n]])'
            elif "TriggerEvent" in trigger_type:
                code = f'MachoInjectResource("{script_name}",[[\n   TriggerEvent("{trigger_name}")\n]])'
            else:
                code = f'MachoInjectResource("{script_name}",[[\n   {trigger_type.split()[-1]}("{trigger_name}")\n]])'
            
            try:
                pyperclip.copy(code)
                messagebox.showinfo("Kopyalandı", f"✅ Trigger kodu panoya kopyalandı!")
            except Exception as e:
                messagebox.showerror("Hata", f"Kopyalama hatası: {e}")
    
    def extract_script_name(self, file_path):
        folder_name = os.path.dirname(file_path).split(os.sep)[0]
        if folder_name and folder_name != '.':
            return folder_name
        file_name = os.path.basename(file_path)
        return os.path.splitext(file_name)[0]
    
    def show_trigger_details(self, trigger):
        detail = f"🎯 {trigger['type']}\n"
        detail += f"📝 Trigger: {trigger['name']}\n"
        detail += f"📁 Dosya: {trigger['file']}\n"
        
        risk_color = {"LOW": "🟢", "MEDIUM": "🟡", "HIGH": "🔴", "CRITICAL": "💀"}
        detail += f"🚨 Risk Seviyesi: {risk_color[trigger['risk']]} {self.risk_levels[trigger['risk']]}\n"
        detail += f"🔗 Tam Yol: {trigger['full_path']}\n"
        
        self.detail_text.delete(1.0, tk.END)
        self.detail_text.insert(1.0, detail)
    
    def show_protection_details(self, trigger):
        self.protection_text.delete(1.0, tk.END)
        
        if trigger['protection_info']:
            self.protection_text.insert(tk.END, "🚨 BU TRIGGER KORUMA ALTINDA!\n\n")
            self.protection_text.insert(tk.END, "Koruma Türleri:\n")
            for protection in trigger['protection_info']:
                self.protection_text.insert(tk.END, f"• {protection}\n")
            self.protection_text.insert(tk.END, "\n⚠️ Dikkatli kullanın!")
        else:
            self.protection_text.insert(tk.END, "✅ Koruma bulunamadı\n")
            self.protection_text.insert(tk.END, "🔓 Güvenle kullanabilirsiniz")
    
    def clear_results(self):
        self.triggers = []
        self.filtered_triggers = []
        self.unique_triggers = set()
        self.anticheat_triggers.clear()
        self.webhooks = []
        self.working_webhooks = []
        self.anticheat_systems = []
        self.skipped_folders = 0
        self.update_treeview()
        self.detail_text.delete(1.0, tk.END)
        self.protection_text.delete(1.0, tk.END)
        self.stats_var.set("🧹 Temizlendi")
        self.filter_var.set("")
        self.type_filter_var.set("all")
        self.risk_filter_var.set("Tümü")
    
    def save_triggers(self):
        if not self.triggers:
            messagebox.showwarning("Uyarı", "Kaydedilecek trigger bulunamadı!")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="Trigger'ları Kaydet",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if file_path:
            try:
                if file_path.endswith('.json'):
                    data = {
                        "scan_info": {
                            "total_triggers": len(self.triggers),
                            "critical_count": len([t for t in self.triggers if t['risk'] == 'CRITICAL']),
                            "high_count": len([t for t in self.triggers if t['risk'] == 'HIGH']),
                            "anticheat_files": list(self.anticheat_triggers),
                            "webhook_count": len(self.working_webhooks),
                            "anticheat_systems": self.anticheat_systems
                        },
                        "triggers": self.triggers
                    }
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(data, f, indent=2, ensure_ascii=False)
                else:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write("🍳 NeverLua - Trigger Finder Raporu\n")
                        f.write("=" * 50 + "\n\n")
                        for trigger in self.triggers:
                            f.write(f"Tür: {trigger['type']}\n")
                            f.write(f"Trigger: {trigger['name']}\n")
                            f.write(f"Dosya: {trigger['file']}\n")
                            f.write(f"Risk: {self.risk_levels[trigger['risk']]}\n")
                            if trigger['protection_info']:
                                f.write(f"Koruma: {', '.join(trigger['protection_info'])}\n")
                            f.write("-" * 40 + "\n")
                
                messagebox.showinfo("Başarılı", f"Trigger'lar kaydedildi:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Hata", f"Kaydetme hatası: {e}")
    
    def show_webhooks(self):
        if not self.working_webhooks:
            messagebox.showinfo("Webhook'lar", "Çalışan webhook bulunamadı.")
            return
        
        webhook_window = tk.Toplevel(self.root)
        webhook_window.title("🌐 Çalışan Webhook'lar")
        webhook_window.geometry("800x400")
        webhook_window.configure(bg="#0d1117")
        
        tree_frame = ttk.Frame(webhook_window, style="TFrame")
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("webhook", "file")
        tree = ttk.Treeview(tree_frame, columns=columns, show="headings", style="Modern.Treeview", height=10)
        
        tree.heading("webhook", text="Webhook URL")
        tree.heading("file", text="Dosya")
        
        tree.column("webhook", width=500)
        tree.column("file", width=250)
        
        for webhook in self.working_webhooks:
            tree.insert("", tk.END, values=(
                webhook['url'],
                webhook['file']
            ))
        
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=tree.yview, style="Modern.Vertical.TScrollbar")
        tree.configure(yscrollcommand=scrollbar.set)
        
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        button_frame = ttk.Frame(webhook_window, style="TFrame")
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(button_frame, text="📋 URL Kopyala", 
                  command=lambda: self.copy_selected_webhook(tree), style="Modern.TButton").pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(button_frame, text="🌐 Tarayıcıda Aç", 
                  command=lambda: self.open_webhook(tree), style="Modern.TButton").pack(side=tk.LEFT, padx=(0, 5))
    
    def show_anticheat_systems(self):
        if not self.anticheat_systems:
            messagebox.showinfo("Anti-Cheat Sistemleri", "Anti-cheat sistemi tespit edilmedi.")
            return
        
        ac_window = tk.Toplevel(self.root)
        ac_window.title("🛡️ Tespit Edilen Anti-Cheat Sistemleri")
        ac_window.geometry("500x300")
        ac_window.configure(bg="#0d1117")
        
        text_area = scrolledtext.ScrolledText(ac_window, 
                                            bg="#21262d", 
                                            fg="#c9d1d9",
                                            font=('Segoe UI', 10),
                                            wrap=tk.WORD)
        text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        text_area.insert(tk.END, "🛡️ TESPİT EDİLEN ANTI-CHEAT SİSTEMLERİ\n\n")
        for system in set(self.anticheat_systems):
            text_area.insert(tk.END, f"• {system}\n")
        
        text_area.config(state=tk.DISABLED)
    
    def copy_selected_webhook(self, tree):
        selection = tree.selection()
        if selection:
            item = tree.item(selection[0])
            webhook_url = item['values'][0]
            pyperclip.copy(webhook_url)
            messagebox.showinfo("Kopyalandı", "Webhook URL panoya kopyalandı!")
    
    def open_webhook(self, tree):
        selection = tree.selection()
        if selection:
            item = tree.item(selection[0])
            webhook_url = item['values'][0]
            webbrowser.open(webhook_url)
    
    def show_stats(self):
        total_triggers = len(self.triggers)
        critical_count = len([t for t in self.triggers if t['risk'] == 'CRITICAL'])
        high_count = len([t for t in self.triggers if t['risk'] == 'HIGH'])
        protected_count = len([t for t in self.triggers if t['protection_info']])
        webhook_count = len(self.working_webhooks)
        anticheat_count = len(set(self.anticheat_systems))
        
        stats_text = f"""📊 İSTATİSTİKLER:

🎯 Toplam Trigger: {total_triggers}
💀 Kritik Risk: {critical_count}
🔴 Yüksek Risk: {high_count}
🛡️ Korumalı Trigger: {protected_count}
🌐 Çalışan Webhook: {webhook_count}
🔍 Anti-Cheat Sistemleri: {anticheat_count}

📈 Güvenlik Skoru: {self.calculate_security_score()}/10"""
        
        messagebox.showinfo("📊 İstatistikler", stats_text)
    
    def calculate_security_score(self):
        if not self.triggers:
            return 0
        
        protected_count = len([t for t in self.triggers if t['protection_info']])
        total_protections = sum(len(t['protection_info']) for t in self.triggers)
        
        score = min(10, (total_protections / len(self.triggers)) * 10)
        return round(score, 1)

def main():
    root = tk.Tk()
    app = ModernTriggerFinder(root)
    root.mainloop()

if __name__ == "__main__":
    main()