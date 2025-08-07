import socket
import subprocess
import datetime
import os
import time
import threading
import logging
from .video_stream import start_stream, stop_stream
from shared.config import MASTER_IP, CONTROL_PORT, VIDEO_PORT, STILL_PORT, HEARTBEAT_PORT

SAVE_DIR = "/home/andrc1/camera_system_integrated_final/captured_images"
streaming = False
streaming_lock = threading.Lock()
jpeg_quality = 80
last_heartbeat = 0
HEARTBEAT_INTERVAL = 1.0
HEARTBEAT_TIMEOUT = 5.0

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def capture_image():
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = os.path.join(SAVE_DIR, f"image_{timestamp}.jpg")
    os.makedirs(SAVE_DIR, exist_ok=True)

    command = ["libcamera-still", "--nopreview", "-o", filename, "--timeout", "1000"]
    logging.info(f"[SLAVE] Running: {' '.join(command)}")

    try:
        subprocess.run(command, timeout=10)
        if os.path.exists(filename):
            logging.info(f"[SLAVE] Image saved as {filename}")
            return filename
        else:
            logging.error("[SLAVE] libcamera-still did not produce output file.")
            return None
    except subprocess.TimeoutExpired:
        logging.error("[SLAVE] Image capture timed out!")
        return None
    except Exception as e:
        logging.error(f"[SLAVE] Error capturing image: {e}")
        return None

def send_image(filename):
    for attempt in range(5):
        try:
            logging.info(f"[SLAVE] Attempting to connect to {MASTER_IP}:{STILL_PORT}...")
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.connect((MASTER_IP, STILL_PORT))
                with open(filename, 'rb') as f:
                    logging.info(f"[SLAVE] Sending image {filename} to master...")
                    s.sendall(f.read())
                    logging.info(f"[SLAVE] Image {filename} sent to master.")
                    return
        except FileNotFoundError:
            logging.error(f"[SLAVE] File not found: {filename}")
            return
        except (ConnectionRefusedError, socket.timeout) as e:
            logging.error(f"[SLAVE] Connection issue: {e}. Attempt {attempt + 1}/5")
            time.sleep(2)
        except Exception as e:
            logging.error(f"[SLAVE] Error sending image: {e}")
            return

def capture_still():
    global streaming
    with streaming_lock:
        was_streaming = streaming
        if streaming:
            logging.info("Pausing video stream for still capture...")
            stop_stream()
            streaming = False
            time.sleep(2.5)

    filename = capture_image()
    if filename:
        send_image(filename)

    if was_streaming:
        logging.info("Resuming video stream after still capture...")
        time.sleep(2.0)
        with streaming_lock:
            streaming = True
        threading.Thread(target=start_stream, daemon=True).start()

def send_heartbeat():
    global last_heartbeat
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    while True:
        try:
            sock.sendto(b"HEARTBEAT", (MASTER_IP, HEARTBEAT_PORT))
            last_heartbeat = time.time()
            time.sleep(HEARTBEAT_INTERVAL)
        except Exception as e:
            logging.error(f"Error sending heartbeat: {e}")
            time.sleep(HEARTBEAT_INTERVAL)

def check_connection():
    global streaming
    while True:
        if streaming and (time.time() - last_heartbeat > HEARTBEAT_TIMEOUT):
            logging.warning("Connection lost. Stopping video stream.")
            with streaming_lock:
                if streaming:
                    stop_stream()
                    streaming = False
        time.sleep(1.0)

def handle_control_commands():
    global streaming, jpeg_quality
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind(("0.0.0.0", CONTROL_PORT))
    logging.info("Listening for control commands on port %s...", CONTROL_PORT)

    while True:
        try:
            data, addr = sock.recvfrom(1024)
            command = data.decode().strip()
            logging.info(f"Received command: {command}")

            if command == "START_STREAM":
                with streaming_lock:
                    if not streaming:
                        streaming = True
                        threading.Thread(target=start_stream, daemon=True).start()
                        logging.info("Starting video stream...")
            elif command == "STOP_STREAM":
                with streaming_lock:
                    if streaming:
                        stop_stream()
                        streaming = False
                        logging.info("Stopping video stream...")
            elif command == "CAPTURE_STILL":
                logging.info("Starting still capture...")
                capture_still()
            elif command == "HIGH_QUALITY":
                jpeg_quality = 80
                logging.info("Set video quality to high")
            elif command == "LOW_QUALITY":
                jpeg_quality = 40
                logging.info("Set video quality to low")
            elif command in ["shutdown", "poweroff", "shut down", "power off"]:
                logging.info("[DEBUG] Shutdown command received. Shutting down...")
                with streaming_lock:
                    if streaming:
                        stop_stream()
                os.system("sudo shutdown now")
            elif command == "reboot":
                logging.info("[DEBUG] Reboot command received. Rebooting...")
                with streaming_lock:
                    if streaming:
                        stop_stream()
                os.system("sudo reboot")
                
        except Exception as e:
            logging.error(f"Error handling control command: {e}")

def main():
    threading.Thread(target=handle_control_commands, daemon=True).start()
    threading.Thread(target=send_heartbeat, daemon=True).start()
    threading.Thread(target=check_connection, daemon=True).start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logging.info("Shutting down still capture service...")
        with streaming_lock:
            if streaming:
                stop_stream()

if __name__ == "__main__":
    main()
