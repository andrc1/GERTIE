import socket
import time
import threading
import os
import logging
from video_stream import start_stream, stop_stream
from still_capture import capture_still

# Global configuration
MASTER_IP = "192.168.0.200"
CONTROL_PORT = 5001
VIDEO_PORT = 5002
STILL_PORT = 6000
HEARTBEAT_PORT = 5003
streaming = False
streaming_lock = threading.Lock()
jpeg_quality = 80

def handle_commands():
    """
    Listens for UDP control commands and starts/stops video streaming or performs a high-resolution still capture.
    """
    global jpeg_quality
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    sock.bind(("0.0.0.0", CONTROL_PORT))
    logging.info("Listening for control commands on port %s...", CONTROL_PORT)
    
    shutdown_commands = {"shutdown", "poweroff", "shut down", "power off"}
    while True:
        try:
            data, addr = sock.recvfrom(1024)
            command = data.decode().strip()
            logging.info("Received command from %s: %s", addr, command)
            
            if command == "START_STREAM":
                with streaming_lock:
                    if not streaming:
                        threading.Thread(target=start_stream, daemon=True).start()
                        logging.info("Starting video stream...")
                    else:
                        logging.info("Video stream is already running")
            elif command == "STOP_STREAM":
                with streaming_lock:
                    if streaming:
                        stop_stream()
                        logging.info("Stopping video stream...")
                    else:
                        logging.info("Video stream is not running")
            elif command == "HIGH_QUALITY":
                with streaming_lock:
                    jpeg_quality = 80
                    logging.info("Set video quality to high")
            elif command == "LOW_QUALITY":
                with streaming_lock:
                    jpeg_quality = 40
                    logging.info("Set video quality to low")
            elif command == "CAPTURE_STILL":
                logging.info("Starting still capture...")
                threading.Thread(target=capture_still, daemon=True).start()
            elif command in shutdown_commands:
                stop_stream()
                logging.info("System shutdown command received. Shutting down...")
                os.system("sudo shutdown now")
                break
            elif command == "reboot":
                stop_stream()
                logging.info("System reboot command received. Rebooting...")
                os.system("sudo reboot")
                break
            else:
                logging.warning("Unknown command received: %s", command)
        
        except Exception as e:
            logging.error("Error handling command: %s", e)
            continue

def main():
    """
    Main entry point for the command handler service.
    """
    # Configure logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )
    
    try:
        handle_commands()
    except KeyboardInterrupt:
        logging.info("KeyboardInterrupt received, stopping...")
        stop_stream()
    except Exception as e:
        logging.error("Unexpected error in main: %s", e)
    finally:
        logging.info("Exiting command handler.")

if __name__ == "__main__":
    main()
