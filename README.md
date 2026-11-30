# Basic Tools

Neverours temel araç koleksiyonu.

## Kaynak (`src`)

| Dosya | Açıklama |
|-------|----------|
| `find.py` | Trigger Finder — FiveM kaynaklarında trigger / webhook tarama |
| `WebhookSystem.py` | Discord webhook yönetimi ve test arayüzü |
| `CfxUnban.bat` | Cfx.re / FiveM ban işlemleri için yardımcı betik |

## Derlenmiş (`output`)

| Dosya | Kaynak |
|-------|--------|
| `TriggerFinder.exe` | `find.py` |
| `WebhookSystem.exe` | `WebhookSystem.py` |
| `ShutdownManager.exe` | Sistem kapatma yöneticisi |
| `obfuscator.exe` | Obfuscator aracı |

## Gereksinimler (Python kaynakları)

```bash
pip install requests pyperclip pillow
```

Python 3.x ve tkinter (Windows ile genelde gelir).

## Lisans

Kişisel kullanım. Sorumlu kullanın.