#!/usr/bin/env python3
import os
import io
import socket
import threading
import logging
import sys
import numpy as np
import cv2
from datetime import datetime
import time
import tkinter as tk
from tkinter import ttk, messagebox, Scale, HORIZONTAL
from PIL import Image, ImageTk, ImageEnhance

# Fix Python path to find shared module
script_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(script_dir)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

# Import from shared config with proper error handling
try:
    from shared.config import MASTER_IP, CONTROL_PORT, VIDEO_PORT, STILL_PORT, HEARTBEAT_PORT, SLAVES, IMAGE_DIR
    logging.info(f"✓ Successfully loaded shared config - Master: {MASTER_IP}")
except ImportError as e:
    logging.error(f"✗ Failed to import shared.config: {e}")
    MASTER_IP = "192.168.0.200"
    CONTROL_PORT = 5001
    VIDEO_PORT = 5002
    STILL_PORT = 6000
    HEARTBEAT_PORT = 5003
    IMAGE_DIR = "captured_images"
    SLAVES = {
        "rep1": {"ip": "192.168.0.201"},
        "rep2": {"ip": "192.168.0.202"},
        "rep3": {"ip": "192.168.0.203"},
        "rep4": {"ip": "192.168.0.204"},
        "rep5": {"ip": "192.168.0.205"},
        "rep6": {"ip": "192.168.0.206"},
        "rep7": {"ip": "192.168.0.207"},
    }

# Audio support
try:
    import pygame
    pygame.mixer.init()
    AUDIO_AVAILABLE = True
except ImportError:
    AUDIO_AVAILABLE = False

# ---------------- Logging ----------------
logging.basicConfig(level=logging.INFO, format='[%(asctime)s] %(levelname)s: %(message)s')

# ---------------- Config ----------------
SLAVE_IPS = [s["ip"] for s in SLAVES.values()]
NUM_ROWS = 2
NUM_COLS = 3
os.makedirs(IMAGE_DIR, exist_ok=True)
streaming_lock = threading.Lock()
streaming = False
active_heartbeats = {}

# Function to play audio
def play_audio():
    if AUDIO_AVAILABLE:
        try:
            possible_paths = [
                os.path.join(script_dir, "film-camera-shutter-11000th-272602.mp3"),
                os.path.join(project_root, "master", "film-camera-shutter-11000th-272602.mp3"),
                "/Users/andrew1/Desktop/new camera system/camera_system_integrated_final/master/film-camera-shutter-11000th-272602.mp3"
            ]
            for audio_file in possible_paths:
                if os.path.exists(audio_file):
                    pygame.mixer.music.load(audio_file)
                    pygame.mixer.music.play()
                    return
        except Exception as e:
            logging.error(f"Audio error: {e}")

# ---------------- Heartbeat Tracking ----------------
def heartbeat_listener():
    sock = None
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind(("0.0.0.0", HEARTBEAT_PORT))
        logging.info("Listening for heartbeats on port %d", HEARTBEAT_PORT)
        
        while True:
            try:
                data, addr = sock.recvfrom(1024)
                ip = addr[0]
                if data.decode().strip() == "HEARTBEAT":
                    active_heartbeats[ip] = time.time()
            except Exception as e:
                logging.error(f"Heartbeat listener error: {e}")
                
    except Exception as e:
        logging.error(f"Failed to setup heartbeat listener: {e}")
    finally:
        if sock:
            sock.close()

def heartbeat_monitor(app):
    while True:
        now = time.time()
        for ip in SLAVE_IPS:
            last = active_heartbeats.get(ip, 0)
            alive = (now - last) < 5
            color = "green" if alive else "red"
            text = "🟢" if alive else "🔴"
            if ip in app.heartbeat_labels:
                try:
                    app.root.after_idle(lambda ip=ip, text=text, color=color: 
                                      app.heartbeat_labels[ip].config(text=text, foreground=color))
                except:
                    pass
        time.sleep(2)

# ---------------- GUI ----------------
class MasterVideoGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Multi-Camera Master Control")
        self.root.configure(bg="black")
        # Fixed window size to prevent scaling issues
        self.root.geometry("1000x700")
        self.root.resizable(False, False)
        self.slave_frames = {}
        self.video_labels = {}
        self.slave_controls = {}
        self.heartbeat_labels = {}
        self.gallery_thumbs = []
        self.device_count = 1
        self.video_socket = None
        self.still_server = None
        self.setup_ui()
        self.start_network_threads()
        logging.info("Video and still image receiving threads started.")

    def start_network_threads(self):
        """Start all network threads"""
        threading.Thread(target=self.receive_video, daemon=True).start()
        threading.Thread(target=self.receive_still, daemon=True).start()
        threading.Thread(target=heartbeat_listener, daemon=True).start()
        threading.Thread(target=heartbeat_monitor, args=(self,), daemon=True).start()

    def setup_ui(self):
        # ORIGINAL styling preserved exactly
        style = ttk.Style()
        style.configure("TFrame", background="black")
        style.configure("TLabel", background="black", foreground="gray")
        style.configure("TButton", background="darkgray", foreground="lightgray")
        style.configure("Main.TFrame", background="black")
        style.configure("Gallery.TFrame", background="black")
        style.configure("Slave.TFrame", background="black")
        style.configure("Dark.TLabel", background="darkgray", foreground="lightgray")
        style.configure("Dark.TButton", background="darkgray", foreground="lightgray")
        style.configure("Vertical.TScrollbar", background="darkgray")
        style.configure("Horizontal.TSeparator", background="darkgray")
        
        self.main_frame = ttk.Frame(self.root, style="Main.TFrame")
        self.main_frame.grid(row=0, column=0, columnspan=3, sticky="nsew")
        
        # Create initial slave control - ORIGINAL way
        self.create_slave_controls("Replica 1", SLAVES["rep1"]["ip"], 0)
        
        self.add_slave_button = ttk.Button(self.root, text="+ Add Replica", command=self.add_slave, style="Dark.TButton")
        self.add_slave_button.grid(row=1, column=0, padx=5, pady=5)
        
        self.remove_slave_button = ttk.Button(self.root, text="- Remove Replica", command=self.remove_slave, style="Dark.TButton")
        self.remove_slave_button.grid(row=1, column=1, padx=5, pady=5)
        
        self.capture_all_button = ttk.Button(self.root, text="Capture All", command=self.capture_all_stills, style="Dark.TButton")
        self.capture_all_button.grid(row=1, column=2, padx=5, pady=5)
        
        self.shutdown_button = ttk.Button(self.root, text="Shutdown All", command=self.shutdown_all, style="Dark.TButton")
        self.shutdown_button.grid(row=2, column=0, columnspan=3, pady=10)
        
        self.reboot_button = ttk.Button(self.root, text="Reboot All", command=self.reboot_all, style="Dark.TButton")
        self.reboot_button.grid(row=3, column=0, columnspan=3, pady=10)
        
        ttk.Separator(self.root, orient="horizontal", style="Horizontal.TSeparator").grid(row=4, columnspan=3, pady=10)
        
        self.gallery_toggle_button = ttk.Button(self.root, text="▼", command=self.toggle_gallery, style="Dark.TLabel")
        self.gallery_toggle_button.grid(row=5, column=1, padx=5, pady=5, sticky="s")
        
        self.gallery_frame = ttk.Frame(self.root, style="Gallery.TFrame")
        self.gallery_frame.grid(row=6, column=0, columnspan=3, sticky="nsew")
        # FIX: Configure gallery frame to use full width
        self.root.grid_rowconfigure(6, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        ttk.Label(self.gallery_frame, text="Captured Stills Gallery", style="TLabel").grid(row=0, column=0, padx=5, pady=5)
        
        self.gallery_canvas = tk.Canvas(self.gallery_frame, bg="black", height=200)
        # HORIZONTAL scrollbar for thumbnail gallery (ONLY gallery fix)
        self.scrollbar = ttk.Scrollbar(self.gallery_frame, orient="horizontal", command=self.gallery_canvas.xview)
        self.gallery_canvas.configure(xscrollcommand=self.scrollbar.set)
        
        self.thumbnails_frame = ttk.Frame(self.gallery_canvas, style="Gallery.TFrame")
        self.thumbnails_frame.bind(
            "<Configure>", lambda e: self.gallery_canvas.configure(scrollregion=self.gallery_canvas.bbox("all"))
        )
        
        self.gallery_canvas.create_window((0, 0), window=self.thumbnails_frame, anchor="nw")
        self.gallery_canvas.grid(row=1, column=0, sticky="nsew")
        self.scrollbar.grid(row=2, column=0, sticky="ew")
        
        # Configure gallery grid weights properly
        self.gallery_frame.grid_rowconfigure(1, weight=1)
        self.gallery_frame.grid_columnconfigure(0, weight=1)

    def create_slave_controls(self, name, ip, index):
        row_frame = ttk.Frame(self.main_frame, style="Slave.TFrame")
        row_frame.grid(row=index // 3, column=index % 3, padx=5, pady=5, sticky="nsew")
        
        name_lbl = ttk.Label(row_frame, text=f"{name} ({ip})", style="TLabel")
        name_lbl.grid(row=0, column=0, columnspan=3)
        
        hb_lbl = ttk.Label(row_frame, text="🟢", foreground="green", style="TLabel")
        hb_lbl.grid(row=0, column=3, padx=5)
        self.heartbeat_labels[ip] = hb_lbl
        
        canvas = tk.Label(row_frame, bg="black")
        canvas.grid(row=1, column=0, columnspan=4, sticky="nsew")
        row_frame.grid_rowconfigure(1, weight=1)
        row_frame.grid_columnconfigure(0, weight=1)
        canvas.config(width=320, height=240)
        self.video_labels[ip] = canvas
        
        ttk.Button(row_frame, text="Start", command=lambda ip=ip: self.send_command(ip, "START_STREAM"), style="Dark.TButton").grid(row=2, column=0, padx=2, pady=2)
        ttk.Button(row_frame, text="Stop", command=lambda ip=ip: self.send_command(ip, "STOP_STREAM"), style="Dark.TButton").grid(row=2, column=1, padx=2, pady=2)
        ttk.Button(row_frame, text="Capture", command=lambda ip=ip: self.capture_still(ip), style="Dark.TButton").grid(row=2, column=2, padx=2, pady=2)
        ttk.Button(row_frame, text="Reboot", command=lambda ip=ip: self.send_command(ip, "REBOOT"), style="Dark.TButton").grid(row=2, column=3, padx=2, pady=2)
        ttk.Button(row_frame, text="Shutdown", command=lambda ip=ip: self.send_command(ip, "SHUTDOWN"), style="Dark.TButton").grid(row=3, column=0, columnspan=4, padx=2, pady=2)
        
        self.slave_frames[name] = row_frame
        self.device_count += 1

    def add_slave(self):
        if self.device_count < 8:
            slave_index = self.device_count
            slave_name = f"rep{slave_index}"
            
            if slave_name in SLAVES:
                slave_ip = SLAVES[slave_name]["ip"]
            else:
                slave_ip = f"192.168.0.{200 + slave_index}"
            
            self.create_slave_controls(f"Replica {slave_index}", slave_ip, slave_index - 1)
            logging.info(f"Added slave: {slave_name} ({slave_ip})")

    def remove_slave(self):
        if self.device_count > 1:
            slave_index = self.device_count - 1
            slave_name = f"Replica {slave_index}"
            frame = self.slave_frames.pop(slave_name, None)
            if frame:
                frame.destroy()
            self.device_count -= 1

    def toggle_gallery(self):
        if self.gallery_frame.winfo_ismapped():
            self.gallery_frame.grid_remove()
            self.gallery_toggle_button.config(text="▲")
        else:
            self.gallery_frame.grid()
            self.gallery_toggle_button.config(text="▼")

    def receive_video(self):
        try:
            self.video_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.video_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.video_socket.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 65536)
            self.video_socket.bind(("0.0.0.0", VIDEO_PORT))
            logging.info("Video socket bound on port %d", VIDEO_PORT)
            
            while True:
                try:
                    data, addr = self.video_socket.recvfrom(65536)
                    ip = addr[0]
                    
                    if ip not in SLAVE_IPS:
                        continue
                    
                    # The issue is that your slave is sending BGR JPEG data
                    # We need to decode it properly and swap color channels
                    image = Image.open(io.BytesIO(data)).convert("RGB")
                    
                    # Swap R and B channels to fix blue skin tones
                    # Split into R, G, B channels
                    r, g, b = image.split()
                    # Merge back as B, G, R (swap red and blue)
                    image = Image.merge("RGB", (b, g, r))
                    
                    image = self.resize_image(image)
                    imgtk = ImageTk.PhotoImage(image)
                    
                    # Thread-safe GUI update
                    self.root.after_idle(lambda ip=ip, imgtk=imgtk: self.update_video_display(ip, imgtk))
                    
                except Exception as e:
                    logging.error("Error receiving video: %s", e)
                    
        except Exception as e:
            logging.error(f"Video receiver setup error: {e}")

    def update_video_display(self, ip, imgtk):
        """Thread-safe video display update"""
        try:
            if ip in self.video_labels:
                self.video_labels[ip].config(image=imgtk)
                self.video_labels[ip].image = imgtk
        except Exception as e:
            logging.error(f"Error updating video display for {ip}: {e}")

    def resize_image(self, image):
        # The cropping issue is likely due to the slave camera configuration
        # For now, just resize the entire received image to fit the display
        # without any aspect ratio constraints that might cause cropping
        
        # Get the original image size
        orig_width, orig_height = image.size
        logging.debug(f"Original image size: {orig_width}x{orig_height}")
        
        # Target display size
        target_width = 320
        target_height = 240
        
        # Simply resize the entire image - don't crop or maintain aspect ratio
        # This will show whatever the camera is sending, even if stretched
        resized = image.resize((target_width, target_height), Image.Resampling.LANCZOS)
        
        return resized

    def receive_still(self):
        """Enhanced still image receiver with proper TCP handling"""
        try:
            self.still_server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.still_server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.still_server.bind(("0.0.0.0", STILL_PORT))
            self.still_server.listen(10)
            logging.info("Still image server listening on port %d", STILL_PORT)
            
            while True:
                try:
                    conn, addr = self.still_server.accept()
                    threading.Thread(target=self.handle_still_connection, 
                                   args=(conn, addr), daemon=True).start()
                except Exception as e:
                    logging.error("Error accepting still connection: %s", e)
                    
        except Exception as e:
            logging.error(f"Still server setup error: {e}")
        finally:
            if self.still_server:
                self.still_server.close()

    def handle_still_connection(self, conn, addr):
        """Handle individual still image connection"""
        try:
            ip = addr[0]
            logging.info(f"Still image connection from {ip}")
            
            data = b""
            conn.settimeout(30.0)
            
            while True:
                try:
                    chunk = conn.recv(8192)
                    if not chunk:
                        break
                    data += chunk
                except socket.timeout:
                    logging.warning(f"Still image timeout from {ip}")
                    break
                except Exception as e:
                    logging.error(f"Error receiving still data from {ip}: {e}")
                    break
                    
            conn.close()
            
            if data:
                slave_name = self.find_slave_name(ip)
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                os.makedirs(IMAGE_DIR, exist_ok=True)
                filename = os.path.join(IMAGE_DIR, f"{slave_name}_{timestamp}.jpg")
                
                with open(filename, "wb") as f:
                    f.write(data)
                
                file_size = len(data) / 1024
                logging.info(f"Saved still image from {slave_name}: {filename} ({file_size:.1f}KB)")
                
                self.root.after_idle(lambda: self.add_to_gallery(filename, slave_name, timestamp))
            else:
                logging.warning(f"No still image data received from {ip}")
                
        except Exception as e:
            logging.error(f"Error handling still connection from {addr[0]}: {e}")
        finally:
            try:
                conn.close()
            except:
                pass

    def add_to_gallery(self, filepath, slave_name, timestamp):
        try:
            image = Image.open(filepath).resize((160, 120)).convert("RGB")
            imgtk = ImageTk.PhotoImage(image)
            
            thumb_frame = tk.Frame(self.thumbnails_frame, bd=1, relief="raised", bg="black")
            thumb_label = tk.Label(thumb_frame, image=imgtk, bg="black")
            thumb_label.image = imgtk
            thumb_label.pack()
            
            caption = tk.Label(thumb_frame, text=f"{slave_name}\n{timestamp}", font=("Arial", 8), fg="gray", bg="black")
            caption.pack()
            
            thumb_label.bind("<Button-1>", lambda e, f=filepath: self.show_full_image(f))
            
            del_button = ttk.Button(thumb_frame, text="Delete", command=lambda: self.delete_image(thumb_frame, filepath), style="Dark.TButton")
            del_button.pack(pady=2)
            
            thumb_frame.pack(side="left", padx=5, pady=5)
            self.gallery_thumbs.append(thumb_frame)
            
            # FIX 3: Enable horizontal scrolling - bind to canvas directly with focus
            self.gallery_canvas.bind("<Button-1>", lambda e: self.gallery_canvas.focus_set())
            self.gallery_canvas.bind("<MouseWheel>", self._on_mousewheel)
            self.gallery_canvas.bind("<Button-4>", self._on_mousewheel)
            self.gallery_canvas.bind("<Button-5>", self._on_mousewheel)
            self.gallery_canvas.bind("<Left>", lambda e: self.gallery_canvas.xview_scroll(-1, "units"))
            self.gallery_canvas.bind("<Right>", lambda e: self.gallery_canvas.xview_scroll(1, "units"))
            
            # Enable drag scrolling
            self.gallery_canvas.bind("<ButtonPress-1>", self._start_scroll)
            self.gallery_canvas.bind("<B1-Motion>", self._do_scroll)
            self.gallery_canvas.configure(scrollregion=self.gallery_canvas.bbox("all"))
            
            # Update scroll region and auto-scroll to newest
            self.thumbnails_frame.update_idletasks()
            self.gallery_canvas.configure(scrollregion=self.gallery_canvas.bbox("all"))
            self.gallery_canvas.xview_moveto(1.0)
            
        except Exception as e:
            logging.error(f"Error adding image to gallery: {e}")

    def _on_mousewheel(self, event):
        """Handle mousewheel scrolling in gallery - improved"""
        try:
            # Handle different platforms and scroll horizontally
            if hasattr(event, 'delta'):
                delta = event.delta
            elif hasattr(event, 'num'):
                delta = 120 if event.num == 4 else -120 if event.num == 5 else 0
            else:
                delta = 0
                
            if delta:
                scroll_amount = -1 if delta > 0 else 1
                self.gallery_canvas.xview_scroll(scroll_amount, "units")
        except Exception as e:
            logging.error(f"Mousewheel scroll error: {e}")

    def _start_scroll(self, event):
        """Start drag scrolling - improved"""
        try:
            self.gallery_canvas.scan_mark(event.x, event.y)
        except Exception as e:
            logging.error(f"Start scroll error: {e}")

    def _do_scroll(self, event):
        """Handle drag scrolling - improved"""
        try:
            self.gallery_canvas.scan_dragto(event.x, event.y, gain=1)
        except Exception as e:
            logging.error(f"Drag scroll error: {e}")

    def show_full_image(self, filepath):
        try:
            top = tk.Toplevel(self.root)
            top.title(os.path.basename(filepath))
            img = Image.open(filepath)
            img = img.resize((int(img.width * 0.4), int(img.height * 0.4)))
            imgtk = ImageTk.PhotoImage(img)
            label = tk.Label(top, image=imgtk, bg="black")
            label.image = imgtk
            label.pack()
        except Exception as e:
            logging.error(f"Error showing full image: {e}")

    def delete_image(self, widget, filepath):
        if messagebox.askyesno("Confirm Delete", f"Delete image {os.path.basename(filepath)}?"):
            try:
                os.remove(filepath)
                widget.destroy()
                if widget in self.gallery_thumbs:
                    self.gallery_thumbs.remove(widget)
                logging.info("Deleted image: %s", filepath)
            except Exception as e:
                logging.error("Failed to delete image: %s", e)

    def find_slave_name(self, ip):
        for name, details in SLAVES.items():
            if details["ip"] == ip:
                return name
        return ip

    def send_command(self, ip, command):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.settimeout(5.0)
            sock.sendto(command.encode(), (ip, CONTROL_PORT))
            sock.close()
            logging.info("Sent command '%s' to %s", command, ip)
                
        except Exception as e:
            logging.error("Failed to send command to %s: %s", ip, e)

    def capture_still(self, ip):
        logging.info(f"Capturing still from {ip}")
        self.send_command(ip, "CAPTURE_STILL")
        play_audio()

    def capture_all_stills(self):
        logging.info("Capturing stills from all slaves")
        for ip in SLAVE_IPS:
            self.send_command(ip, "CAPTURE_STILL")
        play_audio()

    def shutdown_all(self):
        if messagebox.askyesno("Confirm Shutdown", "Shutdown all slave devices?"):
            for ip in SLAVE_IPS:
                # FIX 4: Send multiple command variants for shutdown/reboot
                self.send_command(ip, "SHUTDOWN")
                self.send_command(ip, "shutdown")
                self.send_command(ip, "poweroff")

    def reboot_all(self):
        if messagebox.askyesno("Confirm Reboot", "Reboot all slave devices?"):
            for ip in SLAVE_IPS:
                self.send_command(ip, "REBOOT")
                self.send_command(ip, "reboot")

def launch_gui():
    logging.info("Launching GUI")
    logging.info(f"Master IP: {MASTER_IP}")
    logging.info(f"Video Port: {VIDEO_PORT}")
    logging.info(f"Still Port: {STILL_PORT}")
    logging.info(f"Configured slaves: {list(SLAVES.keys())}")
    
    root = tk.Tk()
    app = MasterVideoGUI(root)
    
    try:
        root.mainloop()
    except Exception as e:
        logging.error(f"GUI error: {e}")

if __name__ == "__main__":
    launch_gui()
