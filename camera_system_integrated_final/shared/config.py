MASTER_IP = "192.168.0.200"
CONTROL_PORT = 5001
VIDEO_PORT = 5002
STILL_PORT = 6000  # Updated to match the port used in the slave scripts
HEARTBEAT_PORT = 5003
SLAVES = {
    "rep1": {"ip": "192.168.0.201"},
    "rep2": {"ip": "192.168.0.202"},
    "rep3": {"ip": "192.168.0.203"},
    "rep4": {"ip": "192.168.0.204"},
    "rep5": {"ip": "192.168.0.205"},
    "rep6": {"ip": "192.168.0.206"},
    "rep7": {"ip": "192.168.0.207"},
}
NUM_ROWS = 2
NUM_COLS = 3
IMAGE_DIR = "captured_images"
