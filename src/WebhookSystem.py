import requests
import time
import tkinter as tk
from tkinter import messagebox, filedialog, scrolledtext
import json
import base64
import threading
import os
import io

try:
    from PIL import Image
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

BG_COLOR = "#0a0a0a"
FG_COLOR = "#ffffff"
BTN_COLOR = "#8b0000"
BTN_HOVER = "#a00000"
ENTRY_BG = "#1a1a1a"
ACCENT_COLOR = "#dc143c"
SUCCESS_COLOR = "#228b22"
BORDER_COLOR = "#8b0000"
HEADER_BG = "#1a0000"
CARD_BG = "#151515"

class WebhookManager:
    @staticmethod
    def validate_webhook(webhook_url):
        try:
            response = requests.get(webhook_url, timeout=5)
            if response.status_code == 200:
                return True, "Webhook geçerli"
            else:
                return False, f"Webhook geçersiz! Hata: {response.status_code}"
        except Exception as e:
            return False, f"Bağlantı hatası: {str(e)}"
    
    @staticmethod
    def get_webhook_info(webhook_url):
        try:
            response = requests.get(webhook_url, timeout=5)
            if response.status_code == 200:
                return True, response.json()
            else:
                return False, None
        except:
            return False, None
    
    @staticmethod
    def send_message(webhook_url, content, username=None, avatar_url=None):
        data = {}
        if content:
            data["content"] = content
        if username:
            data["username"] = username
        if avatar_url:
            if not avatar_url.startswith('data:'):
                avatar_url = f"data:image/jpeg;base64,{avatar_url}"
            if len(avatar_url) <= 2048:
                data["avatar_url"] = avatar_url
            else:
                return False, "Avatar URL çok uzun! (Max 2048 karakter)"
        try:
            response = requests.post(webhook_url, json=data, timeout=10)
            if response.status_code == 204:
                return True, "Başarılı"
            elif response.status_code == 429:
                retry_after = int(response.headers.get("Retry-After", 1))
                return False, f"Rate limit! {retry_after}s bekleyin"
            else:
                return False, f"Hata: {response.status_code}"
        except Exception as e:
            return False, f"Bağlantı hatası: {str(e)}"
    
    @staticmethod
    def update_webhook(webhook_url, name=None, avatar_base64=None):
        data = {}
        if name:
            data['name'] = name
        if avatar_base64:
            if avatar_base64.startswith('data:'):
                avatar_base64 = avatar_base64.split(',', 1)[1] if ',' in avatar_base64 else avatar_base64
            if len(avatar_base64) <= 2048:
                data['avatar'] = avatar_base64
            else:
                return False, f"Avatar çok uzun! ({len(avatar_base64)} karakter, max 2048)"
        try:
            response = requests.patch(webhook_url, json=data, timeout=10)
            if response.status_code == 200:
                return True, "Güncellendi"
            else:
                error_text = response.text[:200] if response.text else ""
                return False, f"Hata: {response.status_code} - {error_text}"
        except Exception as e:
            return False, f"Bağlantı hatası: {str(e)}"
    
    @staticmethod
    def delete_webhook(webhook_url):
        try:
            response = requests.delete(webhook_url, timeout=10)
            if response.status_code == 204:
                return True, "Silindi"
            else:
                return False, f"Hata: {response.status_code}"
        except Exception as e:
            return False, f"Bağlantı hatası: {str(e)}"
    
    @staticmethod
    def optimize_image_for_discord(image_path, max_size_kb=128, max_dimension=128, return_base64_only=False):
        if not PIL_AVAILABLE:
            try:
                with open(image_path, 'rb') as f:
                    image_data = f.read()
                    if len(image_data) > max_size_kb * 1024:
                        return None, "Resim çok büyük!"
                    base64_data = base64.b64encode(image_data).decode('utf-8')
                    if return_base64_only:
                        if len(base64_data) > 2048:
                            return None, "Resim çok büyük!"
                        return base64_data, None
                    else:
                        ext = image_path.split('.')[-1].lower()
                        mime_type = f"image/{ext}" if ext in ['png', 'jpg', 'jpeg', 'gif', 'webp'] else "image/png"
                        result = f"data:{mime_type};base64,{base64_data}"
                        if len(result) > 2048:
                            return None, "Resim çok büyük!"
                        return result, None
            except Exception as e:
                return None, f"Yüklenemedi: {str(e)}"
        try:
            img = Image.open(image_path)
            img.thumbnail((max_dimension, max_dimension), Image.Resampling.LANCZOS)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            output = io.BytesIO()
            quality = 85
            img.save(output, format='JPEG', quality=quality, optimize=True)
            while output.tell() > max_size_kb * 1024 and quality > 30:
                quality -= 10
                output.seek(0)
                output.truncate(0)
                img.save(output, format='JPEG', quality=quality, optimize=True)
            image_data = output.getvalue()
            base64_data = base64.b64encode(image_data).decode('utf-8')
            if return_base64_only:
                if len(base64_data) > 2048:
                    return None, "Resim çok büyük!"
                return base64_data, None
            else:
                result = f"data:image/jpeg;base64,{base64_data}"
                if len(result) > 2048:
                    return None, "Resim çok büyük!"
                return result, None
        except Exception as e:
            return None, f"İşlenemedi: {str(e)}"

class WebhookAttackerGUI:
    def __init__(self, root):
        self.root = root
        self.setup_window()
        self.webhook_urls = []
        self.create_widgets()
    
    def setup_window(self):
        self.root.title("Neverours")
        self.root.geometry("1000x700")
        self.root.configure(bg=BG_COLOR)
        self.root.resizable(False, False)
        self.center_window()
    
    def center_window(self):
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        header = tk.Frame(self.root, bg=HEADER_BG, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        tk.Label(
            header,
            text="Neverours | Webhook Attacker",
            font=("Arial", 20, "bold"),
            bg=HEADER_BG,
            fg=FG_COLOR
        ).pack(pady=15)
        main = tk.Frame(self.root, bg=BG_COLOR)
        main.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        left = tk.Frame(main, bg=CARD_BG, relief=tk.FLAT, bd=1)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        right = tk.Frame(main, bg=CARD_BG, relief=tk.FLAT, bd=1)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        self.create_left_panel(left)
        self.create_right_panel(right)
    
    def create_left_panel(self, parent):
        tk.Label(
            parent,
            text="Webhook URL",
            font=("Arial", 10, "bold"),
            bg=CARD_BG,
            fg=ACCENT_COLOR
        ).pack(pady=(10, 5), padx=10, anchor=tk.W)
        url_frame = tk.Frame(parent, bg=CARD_BG)
        url_frame.pack(padx=10, pady=(0, 10), fill=tk.X)
        self.url_entry = tk.Entry(
            url_frame,
            font=("Consolas", 9),
            bg=ENTRY_BG,
            fg=FG_COLOR,
            insertbackground=FG_COLOR,
            relief=tk.FLAT,
            bd=0
        )
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)
        tk.Button(
            url_frame,
            text="➕",
            command=self.add_webhook,
            bg=SUCCESS_COLOR,
            fg="white",
            activebackground="#32a832",
            font=("Arial", 12),
            width=3,
            relief=tk.FLAT,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=(5, 0))
        list_header = tk.Frame(parent, bg=CARD_BG)
        list_header.pack(padx=10, pady=(0, 5), fill=tk.X)
        tk.Label(
            list_header,
            text="Webhook Listesi",
            font=("Arial", 10, "bold"),
            bg=CARD_BG,
            fg=ACCENT_COLOR
        ).pack(side=tk.LEFT)
        btn_frame = tk.Frame(list_header, bg=CARD_BG)
        btn_frame.pack(side=tk.RIGHT)
        tk.Button(
            btn_frame,
            text="✓",
            command=self.validate_selected_webhook,
            bg=SUCCESS_COLOR,
            fg="white",
            activebackground="#32a832",
            font=("Arial", 9),
            width=2,
            relief=tk.FLAT,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=1)
        tk.Button(
            btn_frame,
            text="✗",
            command=self.remove_selected_webhook,
            bg=ACCENT_COLOR,
            fg="white",
            activebackground="#ff1744",
            font=("Arial", 9),
            width=2,
            relief=tk.FLAT,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=1)
        tk.Button(
            btn_frame,
            text="🗑",
            command=self.clear_all_webhooks,
            bg=ACCENT_COLOR,
            fg="white",
            activebackground="#ff1744",
            font=("Arial", 9),
            width=2,
            relief=tk.FLAT,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=1)
        list_frame = tk.Frame(parent, bg=CARD_BG)
        list_frame.pack(padx=10, pady=(0, 10), fill=tk.BOTH, expand=True)
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.webhook_listbox = tk.Listbox(
            list_frame,
            bg=ENTRY_BG,
            fg=FG_COLOR,
            selectbackground=BTN_COLOR,
            selectforeground=FG_COLOR,
            font=("Consolas", 8),
            yscrollcommand=scrollbar.set,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0
        )
        self.webhook_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.webhook_listbox.yview)
        tk.Label(
            parent,
            text="Webhook Bilgileri",
            font=("Arial", 10, "bold"),
            bg=CARD_BG,
            fg=ACCENT_COLOR
        ).pack(padx=10, pady=(0, 5), anchor=tk.W)
        info_input_frame = tk.Frame(parent, bg=CARD_BG)
        info_input_frame.pack(padx=10, pady=(0, 5), fill=tk.X)
        self.info_url_entry = tk.Entry(
            info_input_frame,
            font=("Consolas", 9),
            bg=ENTRY_BG,
            fg=FG_COLOR,
            insertbackground=FG_COLOR,
            relief=tk.FLAT,
            bd=0
        )
        self.info_url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5)
        tk.Button(
            info_input_frame,
            text="ℹ",
            command=self.get_webhook_info,
            bg=BTN_COLOR,
            fg="white",
            activebackground=BTN_HOVER,
            font=("Arial", 10),
            width=3,
            relief=tk.FLAT,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=(5, 0))
        self.info_text = scrolledtext.ScrolledText(
            parent,
            height=8,
            bg=ENTRY_BG,
            fg=FG_COLOR,
            font=("Consolas", 8),
            wrap=tk.WORD,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0
        )
        self.info_text.pack(padx=10, pady=(0, 10), fill=tk.BOTH, expand=True)
    
    def create_right_panel(self, parent):
        tk.Label(
            parent,
            text="Mesaj İçeriği",
            font=("Arial", 10, "bold"),
            bg=CARD_BG,
            fg=ACCENT_COLOR
        ).pack(padx=10, pady=(10, 5), anchor=tk.W)
        self.message_text = scrolledtext.ScrolledText(
            parent,
            height=5,
            bg=ENTRY_BG,
            fg=FG_COLOR,
            insertbackground=FG_COLOR,
            font=("Arial", 10),
            wrap=tk.WORD,
            relief=tk.FLAT,
            bd=0,
            highlightthickness=0
        )
        self.message_text.pack(padx=10, pady=(0, 10), fill=tk.X)
        custom_frame = tk.Frame(parent, bg=CARD_BG)
        custom_frame.pack(padx=10, pady=(0, 10), fill=tk.X)
        tk.Label(
            custom_frame,
            text="Özelleştirme",
            font=("Arial", 10, "bold"),
            bg=CARD_BG,
            fg=ACCENT_COLOR
        ).pack(anchor=tk.W, pady=(0, 5))
        name_frame = tk.Frame(custom_frame, bg=CARD_BG)
        name_frame.pack(pady=2, fill=tk.X)
        self.use_custom_username = tk.BooleanVar()
        tk.Checkbutton(
            name_frame,
            text="İsim",
            variable=self.use_custom_username,
            bg=CARD_BG,
            fg=FG_COLOR,
            selectcolor=ENTRY_BG,
            activebackground=CARD_BG,
            activeforeground=FG_COLOR,
            font=("Arial", 9),
            command=self.toggle_username_field
        ).pack(side=tk.LEFT)
        self.username_entry = tk.Entry(
            name_frame,
            font=("Arial", 9),
            bg=ENTRY_BG,
            fg=FG_COLOR,
            insertbackground=FG_COLOR,
            relief=tk.FLAT,
            bd=0,
            state=tk.DISABLED
        )
        self.username_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, ipady=3)
        avatar_frame = tk.Frame(custom_frame, bg=CARD_BG)
        avatar_frame.pack(pady=2, fill=tk.X)
        self.use_custom_avatar = tk.BooleanVar()
        tk.Checkbutton(
            avatar_frame,
            text="Avatar",
            variable=self.use_custom_avatar,
            bg=CARD_BG,
            fg=FG_COLOR,
            selectcolor=ENTRY_BG,
            activebackground=CARD_BG,
            activeforeground=FG_COLOR,
            font=("Arial", 9),
            command=self.toggle_avatar_field
        ).pack(side=tk.LEFT)
        self.avatar_entry = tk.Entry(
            avatar_frame,
            font=("Arial", 9),
            bg=ENTRY_BG,
            fg=FG_COLOR,
            insertbackground=FG_COLOR,
            relief=tk.FLAT,
            bd=0,
            state=tk.DISABLED
        )
        self.avatar_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5, ipady=3)
        self.browse_avatar_btn = tk.Button(
            avatar_frame,
            text="📁",
            command=self.browse_avatar_image,
            bg=BTN_COLOR,
            fg="white",
            activebackground=BTN_HOVER,
            font=("Arial", 9),
            width=3,
            state=tk.DISABLED,
            relief=tk.FLAT,
            cursor="hand2"
        )
        self.browse_avatar_btn.pack(side=tk.LEFT, padx=(2, 0))
        settings_frame = tk.Frame(parent, bg=CARD_BG)
        settings_frame.pack(padx=10, pady=(0, 10), fill=tk.X)
        tk.Label(
            settings_frame,
            text="Ayarlar",
            font=("Arial", 10, "bold"),
            bg=CARD_BG,
            fg=ACCENT_COLOR
        ).pack(anchor=tk.W, pady=(0, 5))
        repeat_frame = tk.Frame(settings_frame, bg=CARD_BG)
        repeat_frame.pack(fill=tk.X)
        tk.Label(
            repeat_frame,
            text="Tekrar",
            font=("Arial", 9),
            bg=CARD_BG,
            fg=FG_COLOR,
            width=8
        ).pack(side=tk.LEFT)
        self.repeat_entry = tk.Entry(
            repeat_frame,
            font=("Arial", 9),
            bg=ENTRY_BG,
            fg=FG_COLOR,
            insertbackground=FG_COLOR,
            width=8,
            relief=tk.FLAT,
            bd=0
        )
        self.repeat_entry.insert(0, "1")
        self.repeat_entry.pack(side=tk.LEFT, padx=5, ipady=3)
        tk.Label(
            repeat_frame,
            text="Bekleme (sn)",
            font=("Arial", 9),
            bg=CARD_BG,
            fg=FG_COLOR,
            width=12
        ).pack(side=tk.LEFT)
        self.interval_entry = tk.Entry(
            repeat_frame,
            font=("Arial", 9),
            bg=ENTRY_BG,
            fg=FG_COLOR,
            insertbackground=FG_COLOR,
            width=8,
            relief=tk.FLAT,
            bd=0
        )
        self.interval_entry.insert(0, "1.0")
        self.interval_entry.pack(side=tk.LEFT, padx=5, ipady=3)
        self.send_btn = tk.Button(
            parent,
            text="MESAJ GÖNDER",
            command=self.send_messages,
            bg=SUCCESS_COLOR,
            fg="white",
            activebackground="#32a832",
            font=("Arial", 14, "bold"),
            relief=tk.FLAT,
            cursor="hand2",
            pady=10
        )
        self.send_btn.pack(padx=10, pady=10, fill=tk.X)
        delete_section = tk.Frame(parent, bg=CARD_BG)
        delete_section.pack(padx=10, pady=(0, 10), fill=tk.X)
        tk.Label(
            delete_section,
            text="Webhook Silme",
            font=("Arial", 10, "bold"),
            bg=CARD_BG,
            fg=ACCENT_COLOR
        ).pack(anchor=tk.W, pady=(0, 5))
        delete_frame = tk.Frame(delete_section, bg=CARD_BG)
        delete_frame.pack(fill=tk.X)
        self.delete_url_entry = tk.Entry(
            delete_frame,
            font=("Consolas", 9),
            bg=ENTRY_BG,
            fg=FG_COLOR,
            insertbackground=FG_COLOR,
            relief=tk.FLAT,
            bd=0
        )
        self.delete_url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=3)
        tk.Button(
            delete_frame,
            text="Sil",
            command=self.delete_webhook_by_url,
            bg=ACCENT_COLOR,
            fg="white",
            activebackground="#ff1744",
            font=("Arial", 9, "bold"),
            width=6,
            relief=tk.FLAT,
            cursor="hand2"
        ).pack(side=tk.LEFT, padx=(5, 0))
    
    def add_webhook(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Uyarı", "Webhook URL girin!")
            return
        success, message = WebhookManager.validate_webhook(url)
        if success:
            if url not in self.webhook_urls:
                self.webhook_urls.append(url)
                self.webhook_listbox.insert(tk.END, url)
                self.url_entry.delete(0, tk.END)
                messagebox.showinfo("Başarılı", "Eklendi!")
            else:
                messagebox.showwarning("Uyarı", "Zaten listede!")
        else:
            messagebox.showerror("Hata", message)
    
    def remove_selected_webhook(self):
        selection = self.webhook_listbox.curselection()
        if not selection:
            messagebox.showwarning("Uyarı", "Webhook seçin!")
            return
        index = selection[0]
        url = self.webhook_urls[index]
        if messagebox.askyesno("Onay", f"Webhook'u silmek istediğinize emin misiniz?\n{url[:50]}..."):
            success, msg = WebhookManager.delete_webhook(url)
            if success:
                self.webhook_urls.pop(index)
                self.webhook_listbox.delete(index)
                messagebox.showinfo("Başarılı", "Webhook silindi!")
            else:
                self.webhook_urls.pop(index)
                self.webhook_listbox.delete(index)
                messagebox.showwarning("Uyarı", f"Webhook listeden kaldırıldı ancak silme hatası: {msg}")
    
    def clear_all_webhooks(self):
        if messagebox.askyesno("Onay", "Tümünü silmek istediğinize emin misiniz?"):
            self.webhook_urls.clear()
            self.webhook_listbox.delete(0, tk.END)
    
    def validate_selected_webhook(self):
        selection = self.webhook_listbox.curselection()
        if not selection:
            messagebox.showwarning("Uyarı", "Webhook seçin!")
            return
        url = self.webhook_urls[selection[0]]
        success, message = WebhookManager.validate_webhook(url)
        if success:
            messagebox.showinfo("Başarılı", message)
        else:
            messagebox.showerror("Hata", message)
    
    def toggle_username_field(self):
        if self.use_custom_username.get():
            self.username_entry.config(state=tk.NORMAL)
        else:
            self.username_entry.config(state=tk.DISABLED)
    
    def toggle_avatar_field(self):
        if self.use_custom_avatar.get():
            self.avatar_entry.config(state=tk.NORMAL)
            self.browse_avatar_btn.config(state=tk.NORMAL)
        else:
            self.avatar_entry.config(state=tk.DISABLED)
            self.browse_avatar_btn.config(state=tk.DISABLED)
    
    def browse_avatar_image(self):
        filename = filedialog.askopenfilename(
            title="Avatar Seç",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.webp"), ("All files", "*.*")]
        )
        if filename:
            self.avatar_entry.delete(0, tk.END)
            self.avatar_entry.insert(0, filename)
    
    def send_messages(self):
        if not self.webhook_urls:
            messagebox.showwarning("Uyarı", "En az bir webhook ekleyin!")
            return
        message = self.message_text.get("1.0", tk.END).strip()
        if not message:
            messagebox.showwarning("Uyarı", "Mesaj girin!")
            return
        try:
            repeat_count = int(self.repeat_entry.get())
            interval = float(self.interval_entry.get())
        except ValueError:
            messagebox.showerror("Hata", "Geçerli sayılar girin!")
            return
        name = None
        if self.use_custom_username.get():
            name = self.username_entry.get().strip()
            if not name:
                messagebox.showwarning("Uyarı", "İsim girin!")
                return
        avatar_base64 = None
        avatar_url_for_message = None
        if self.use_custom_avatar.get():
            avatar_path = self.avatar_entry.get().strip()
            if avatar_path:
                avatar_base64, error = WebhookManager.optimize_image_for_discord(avatar_path, return_base64_only=True)
                if error:
                    messagebox.showerror("Hata", error)
                    return
                avatar_url_for_message, error = WebhookManager.optimize_image_for_discord(avatar_path, return_base64_only=False)
                if error:
                    messagebox.showerror("Hata", error)
                    return
        self.send_btn.config(state=tk.DISABLED)
        def send_thread():
            update_success = 0
            update_failed = 0
            if name or avatar_base64:
                for webhook_url in self.webhook_urls:
                    success, msg = WebhookManager.update_webhook(webhook_url, name, avatar_base64)
                    if success:
                        update_success += 1
                    else:
                        update_failed += 1
                    time.sleep(0.5)
            total_sent = 0
            total_failed = 0
            for i in range(repeat_count):
                for webhook_url in self.webhook_urls:
                    success, msg = WebhookManager.send_message(
                        webhook_url, message, name, avatar_url_for_message
                    )
                    if success:
                        total_sent += 1
                    else:
                        total_failed += 1
                    time.sleep(interval)
            self.root.after(0, lambda: self.send_btn.config(state=tk.NORMAL))
            result_msg = f"Mesaj Gönderimi:\nBaşarılı: {total_sent}\nBaşarısız: {total_failed}"
            if name or avatar_base64:
                result_msg += f"\n\nGüncelleme:\nBaşarılı: {update_success}\nBaşarısız: {update_failed}"
            self.root.after(0, lambda: messagebox.showinfo("Tamamlandı", result_msg))
        threading.Thread(target=send_thread, daemon=True).start()
    
    def get_webhook_info(self):
        url = self.info_url_entry.get().strip()
        if not url:
            messagebox.showwarning("Uyarı", "Webhook URL girin!")
            return
        success, data = WebhookManager.get_webhook_info(url)
        if success:
            self.info_text.delete("1.0", tk.END)
            info_str = json.dumps(data, indent=2, ensure_ascii=False)
            self.info_text.insert("1.0", info_str)
        else:
            messagebox.showerror("Hata", "Bilgiler alınamadı!")
    
    def delete_webhook_by_url(self):
        url = self.delete_url_entry.get().strip()
        if not url:
            messagebox.showwarning("Uyarı", "Webhook URL girin!")
            return
        if messagebox.askyesno("Onay", "Silmek istediğinize emin misiniz?"):
            success, message = WebhookManager.delete_webhook(url)
            if success:
                messagebox.showinfo("Başarılı", message)
                self.delete_url_entry.delete(0, tk.END)
                if url in self.webhook_urls:
                    index = self.webhook_urls.index(url)
                    self.webhook_urls.pop(index)
                    self.webhook_listbox.delete(index)
            else:
                messagebox.showerror("Hata", message)

def main():
    root = tk.Tk()
    app = WebhookAttackerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
