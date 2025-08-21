import requests
from bs4 import BeautifulSoup
import tkinter as tk
from tkinter import messagebox
import threading
import time
from urllib.parse import urlparse, urljoin

# Global değişkenler
foundLinks = set()  # set kullanarak tekrarları engelle
pause_crawl = False

# Tkinter arayüz
window = tk.Tk()
window.geometry("700x600")
window.title("Link Alma")

# Label ve Entry
tk.Label(window, text="Enter URL (örnek: example.com)").pack(pady=5)
my_entry = tk.Entry(window, width=50)
my_entry.pack(pady=5)

# Text widget + Scrollbar
text_frame = tk.Frame(window)
text_frame.pack(pady=10, fill="both", expand=True)

scrollbar = tk.Scrollbar(text_frame)
scrollbar.pack(side="right", fill="y")

text_box = tk.Text(text_frame, yscrollcommand=scrollbar.set, wrap="word")
text_box.pack(fill="both", expand=True)
scrollbar.config(command=text_box.yview)

# Web isteği
def make_request(url):
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, "html.parser")
        return soup
    except:
        text_box.insert("end", f"Hata: {url} adresine bağlanılamadı\n")
        return None

# Recursive crawl
def crawl(url, target_domain):
    global pause_crawl, foundLinks
    links = make_request(url)
    if not links:
        return
    for link in links.find_all('a'):
        while pause_crawl:
            time.sleep(0.2)

        href = link.get('href')
        if not href:
            continue

        full_url = urljoin(url, href)  # Relative URL’yi tam URL’ye çevir
        parsed = urlparse(full_url)

        # Dahili linkler
        if parsed.netloc == target_domain and full_url not in foundLinks:
            foundLinks.add(full_url)
            text_box.insert("end", full_url + "\n")
            text_box.see("end")
            crawl(full_url, target_domain)

# Buton fonksiyonu
def crawl_button():
    global foundLinks, pause_crawl
    foundLinks = set()
    pause_crawl = False
    text_box.delete("1.0", "end")

    domain = my_entry.get().strip()
    if not domain:
        messagebox.showwarning("Uyarı", "Lütfen bir URL girin!")
        return

    if not domain.startswith("http"):
        target_url = f"https://{domain}"
    else:
        target_url = domain

    target_domain = urlparse(target_url).netloc

    thread = threading.Thread(target=crawl, args=(target_url, target_domain))
    thread.start()

# Duraklat / Devam et fonksiyonları
def pause():
    global pause_crawl
    pause_crawl = True

def resume():
    global pause_crawl
    pause_crawl = False

# Butonlar
button_frame = tk.Frame(window)
button_frame.pack(pady=5)

tk.Button(button_frame, text="Start", command=crawl_button).pack(side="left", padx=5)
tk.Button(button_frame, text="Pause", command=pause).pack(side="left", padx=5)
tk.Button(button_frame, text="Continue", command=resume).pack(side="left", padx=5)

window.mainloop()
