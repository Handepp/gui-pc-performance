import customtkinter
import psutil
from pynvml import *
import httpx
import asyncio
import threading

try:
    nvmlInit()
    GPU_AVAILABLE = True
except:
    GPU_AVAILABLE = False

async def get_esp_temperature():

    ESP32_IP = "192.168.0.176"
    url = f"http://{ESP32_IP}/suhu"

    try:
        print(f"Fetching temperature from {url}...")
        async with httpx.AsyncClient() as client:
            response = await client.get(url)
            print(f"HTTP Status: {response.status_code}")
        temp_str = response.text.strip()  # ambil string
        data = float(temp_str)     # konversi ke float
        print(data)
        status_label.configure(text=f"● SENSOR ONLINE")
        return data.get("temperature", "N/A")

    except Exception:
        status_label.configure(text=f"● SENSOR OFFLINE", text_color="red")
        return "N/A"
    
def update_temperature():
    async def fetch_temp():
        temp = await get_esp_temperature()
        temp_label.configure(text=f"🌡 Room Temp : {temp}°C")

    asyncio.run(fetch_temp()) 


def get_system_usage():

    cpu = psutil.cpu_percent()
    ram = psutil.virtual_memory().percent

    gpu = 0

    if GPU_AVAILABLE:
        try:
            handle = nvmlDeviceGetHandleByIndex(0)
            util = nvmlDeviceGetUtilizationRates(handle)
            gpu = util.gpu
        except:
            gpu = 0

    return cpu, ram, gpu

prev_net = psutil.net_io_counters()

def get_network_speed():

    global prev_net

    current = psutil.net_io_counters()

    upload = (current.bytes_sent - prev_net.bytes_sent) / 1024
    download = (current.bytes_recv - prev_net.bytes_recv) / 1024

    prev_net = current

    return upload, download


def update_dashboard():

    cpu, ram, gpu = get_system_usage()

    cpu_label.configure(text=f"🖥 CPU : {cpu}%")
    ram_label.configure(text=f"💾 RAM : {ram}%")
    gpu_label.configure(text=f"🎮 GPU : {gpu}%")

    upload, download = get_network_speed()

    upload_label.configure(text=f"⬆ Upload : {upload:.1f} KB/s")
    download_label.configure(text=f"⬇ Download : {download:.1f} KB/s")

    threading.Thread(target=update_temperature, daemon=True).start()

    app.after(1000, update_dashboard)



app = customtkinter.CTk()

app.attributes("-topmost", True)
app.geometry("600x250")
app.title("PC Monitoring Dashboard")

app.grid_columnconfigure((0,1,2), weight=1)
app.grid_rowconfigure(0, weight=1)

# Frame 1
frame1 = customtkinter.CTkFrame(app, corner_radius=15)
frame1.pack(padx=20, pady=20)
frame1.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")

title1 = customtkinter.CTkLabel(frame1, text="System Monitor", font=("Arial",16,"bold"))
title1.pack(pady=10)

cpu_label = customtkinter.CTkLabel(frame1, text="CPU : 0%")
cpu_label.pack(pady=10)

ram_label = customtkinter.CTkLabel(frame1, text="RAM : 0%")
ram_label.pack(pady=10)

gpu_label = customtkinter.CTkLabel(frame1, text="GPU : 0%")
gpu_label.pack(pady=10)

# Frame 2

frame2 = customtkinter.CTkFrame(app)
frame2.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")

status_label = customtkinter.CTkLabel(
    frame2,
    text="Sensor Status : N/A",
    text_color="green"
)
status_label.pack(pady=10)

title2 = customtkinter.CTkLabel(frame2, text="Environment", font=("Arial",16,"bold"))
title2.pack(pady=10)

temp_label = customtkinter.CTkLabel(frame2, text="Room Temperature : N/A")
temp_label.pack(pady=20)

# Frame 3
frame3 = customtkinter.CTkFrame(app)
frame3.grid(row=0, column=2, padx=10, pady=10, sticky="nsew")

title3 = customtkinter.CTkLabel(frame3, text="Network", font=("Arial",16,"bold"))
title3.pack(pady=10)

upload_label = customtkinter.CTkLabel(frame3, text="Upload : 0 KB/s")
upload_label.pack(pady=10)

download_label = customtkinter.CTkLabel(frame3, text="Download : 0 KB/s")
download_label.pack(pady=10)

# ===== Input Box (span 3 kolom) =====
entry = customtkinter.CTkEntry(app, placeholder_text="Command...")
entry.grid(row=1, column=0, columnspan=3, padx=10, pady=10, sticky="ew")

update_dashboard()

app.mainloop()