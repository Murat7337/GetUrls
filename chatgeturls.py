import requests
from bs4 import BeautifulSoup
import tkinter as tk
from tkinter import messagebox
import threading
from urllib.parse import urlparse

# Global listeler
internal_links = []
external_links = []
other_links = []

# Tkinter arayüz
window = tk.Tk()
window.geometry("900x600")
window.title("Kategorili Web Crawler")

# Üst frame: Entry + Buton
top_frame = tk.Frame(window)
top_frame.pack(pady=5)

tk.Label(top_frame, text="Enter URL (örnek: example.com)").pack(side="left", padx=5)

my_entry = tk.Entry(top_frame, width=50)
my_entry.pack(side="left", padx=5)

# Alt frame: 3 Text widget yan yana
text_frame = tk.Frame(window)
text_frame.pack(fill="both", expand=True)

# Helper: Text widget + Scrollbar oluştur
def create_text_frame(parent, label_text):
    frame = tk.Frame(parent)
    frame.pack(side="left", fill="both", expand=True, padx=5)
    tk.Label(frame, text=label_text, font=("Arial", 12, "bold")).pack()
    scrollbar = tk.Scrollbar(frame)
    scrollbar.pack(side="right", fill="y")
    text = tk.Text(frame, yscrollcommand=scrollbar.set, wrap="word")
    text.pack(fill="both", expand=True)
    scrollbar.config(command=text.yview)
    return text

internal_text = create_text_frame(text_frame, "Dahili Linkler")
external_text = create_text_frame(text_frame, "Harici Linkler")
other_text = create_text_frame(text_frame, "Diğer Linkler")

# Web isteği
def make_request(url):
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.text, "html.parser")
        return soup
    except:
        return None

# Recursive crawl
def crawl(url, target_domain):
    links = make_request(url)
    if not links:
        return
    for link in links.find_all('a'):
        href = link.get('href')
        if not href:
            continue
        if "#" in href:
            href = href.split('#')[0]

        parsed_href = urlparse(href)
        href_domain = parsed_href.netloc

        # Dahili link
        if href_domain == target_domain or (href.startswith("/") or target_domain in href):
            full_url = href if href.startswith("http") else f"https://{target_domain}{href}"
            if full_url not in internal_links:
                internal_links.append(full_url)
                internal_text.insert("end", full_url + "\n")
                internal_text.see("end")
                crawl(full_url, target_domain)

        # Harici link
        elif href_domain != "" and href_domain != target_domain:
            if href not in external_links:
                external_links.append(href)
                external_text.insert("end", href + "\n")
                external_text.see("end")

        # Mailto veya tel gibi diğer linkler
        elif href.startswith("mailto:") or href.startswith("tel:"):
            if href not in other_links:
                other_links.append(href)
                other_text.insert("end", href + "\n")
                other_text.see("end")

# Buton fonksiyonu
def crawl_button():
    global internal_links, external_links, other_links
    internal_links = []
    external_links = []
    other_links = []

    internal_text.delete("1.0", "end")
    external_text.delete("1.0", "end")
    other_text.delete("1.0", "end")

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

# Buton
my_button = tk.Button(top_frame, text="Crawl", command=crawl_button)
my_button.pack(side="left", padx=5)

window.mainloop()
