import socket
import tkinter as tk
from tkinter import ttk, messagebox

def discover_synology(timeout=2):
    message = b"M-SEARCH * HTTP/1.1\r\nHOST:239.255.255.250:1900\r\nST:upnp:rootdevice\r\nMX:2\r\nMAN:\"ssdp:discover\"\r\n\r\n"
    discovered = []

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
    sock.settimeout(timeout)

    sock.sendto(message, ("239.255.255.250", 1900))

    try:
        while True:
            data, addr = sock.recvfrom(1024)
            if b"Synology" in data:
                discovered.append((addr[0], data.decode(errors="ignore")))
    except socket.timeout:
        pass

    return discovered

def run_discovery():
    result_box.delete(*result_box.get_children())
    nas_list = discover_synology()
    if nas_list:
        for ip, info in nas_list:
            model = "알 수 없음"
            for line in info.split("\r\n"):
                if "SERVER:" in line:
                    model = line.strip()
            result_box.insert("", "end", values=(ip, model))
    else:
        messagebox.showinfo("검색 결과", "Synology NAS 없음")

# GUI 구성
root = tk.Tk()
root.title("Synology NAS 탐지기")
root.geometry("500x300")

frame = ttk.Frame(root, padding=10)
frame.pack(fill="both", expand=True)

btn = ttk.Button(frame, text="NAS 검색 (새로고침)", command=run_discovery)
btn.pack(pady=10)

cols = ("IP 주소", "모델 정보")
result_box = ttk.Treeview(frame, columns=cols, show="headings")
for col in cols:
    result_box.heading(col, text=col)
    result_box.column(col, width=200)
result_box.pack(fill="both", expand=True)

root.mainloop()
