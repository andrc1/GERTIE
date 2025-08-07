import socket
import time
import cv2
import threading
import logging
from picamera2 import Picamera2

# Import from shared config
try:
    from shared.config import MASTER_IP, VIDEO_PORT
    logging.info(f"✓ Loaded config: Master={MASTER_IP}, Video Port={VIDEO_PORT}")
except ImportError:
    # Fallback values matching your config
    MASTER_IP = "192.168.0.200"
    VIDEO_PORT = 5002
    logging.warning("⚠ Using fallback config values")

# Global state
streaming = False
streaming_lock = threading.Lock()
jpeg_quality = 80
MAX_RETRIES = 5
RETRY_DELAY = 2.0

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def start_stream():
    """Start video streaming with enhanced error handling and debugging"""
    global streaming, jpeg_quality
    
    with streaming_lock:
        if streaming:
            logging.warning("⚠ Video stream is already running")
            return
        streaming = True

    picam2 = None
    sock = None
    retry_count = 0
    frame_count = 0
    last_log_time = time.time()

    logging.info("🚀 Starting video stream...")

    try:
        # Initialize camera with optimized settings
        picam2 = Picamera2()
        
        # Configure camera for streaming
        video_config = picam2.create_video_configuration(
            main={"size": (640, 480), "format": "RGB888"},
            controls={"FrameRate": 30}  # Set target frame rate
        )
        picam2.configure(video_config)
        picam2.start()
        
        logging.info("✓ Camera initialized successfully")
        logging.info(f"📹 Camera configuration: 640x480 RGB888 @ 30fps")
        logging.info(f"🎯 Streaming to {MASTER_IP}:{VIDEO_PORT}")
        
        # Allow camera to stabilize
        time.sleep(2.0)

        # Create UDP socket with optimized settings
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 262144)  # 256KB send buffer
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        logging.info("✓ Network socket configured")
        
        start_time = time.time()
        
        while streaming:
            try:
                # Capture frame
                frame = picam2.capture_array()
                
                # Convert color space (RGB to BGR for OpenCV)
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                
                # Encode as JPEG with quality setting
                encode_params = [cv2.IMWRITE_JPEG_QUALITY, jpeg_quality]
                success, encoded = cv2.imencode(".jpg", frame, encode_params)
                
                if not success:
                    logging.error("✗ Failed to encode frame")
                    continue
                
                # Send frame to master
                frame_data = encoded.tobytes()
                sock.sendto(frame_data, (MASTER_IP, VIDEO_PORT))
                
                frame_count += 1
                
                # Log statistics every 10 seconds
                current_time = time.time()
                if current_time - last_log_time >= 10.0:
                    elapsed = current_time - start_time
                    fps = frame_count / elapsed if elapsed > 0 else 0
                    data_rate = (frame_count * len(frame_data)) / (1024 * 1024) / elapsed  # MB/s
                    
                    logging.info(f"📊 Streaming stats: {fps:.1f} fps, {data_rate:.2f} MB/s, {len(frame_data)} bytes/frame")
                    last_log_time = current_time
                
                # Control frame rate (approximately 30 FPS)
                time.sleep(0.033)
                
                # Reset retry count on successful transmission
                retry_count = 0
                
            except socket.error as e:
                logging.error(f"✗ Network error while streaming: {e}")
                retry_count += 1
                
                if retry_count >= MAX_RETRIES:
                    logging.error(f"✗ Max retries ({MAX_RETRIES}) reached. Stopping video stream.")
                    break
                    
                logging.warning(f"⚠ Retrying in {RETRY_DELAY} seconds... (attempt {retry_count}/{MAX_RETRIES})")
                time.sleep(RETRY_DELAY)
                
            except Exception as e:
                logging.error(f"✗ Unexpected error in video stream: {e}")
                retry_count += 1
                
                if retry_count >= MAX_RETRIES:
                    break
                    
                time.sleep(1.0)
                
    except Exception as e:
        logging.error(f"✗ Critical error in video streaming: {e}")
        
    finally:
        # Cleanup camera
        if picam2:
            try:
                picam2.stop()
                picam2.close()
                del picam2
                logging.info("✓ Camera stopped and cleaned up")
            except Exception as e:
                logging.error(f"✗ Error stopping camera: {e}")

        # Cleanup socket
        if sock:
            try:
                sock.close()
                logging.info("✓ Network socket closed")
            except Exception as e:
                logging.error(f"✗ Error closing socket: {e}")

        # Update global state
        with streaming_lock:
            streaming = False
            
        # Final statistics
        if frame_count > 0:
            elapsed = time.time() - start_time
            avg_fps = frame_count / elapsed if elapsed > 0 else 0
            logging.info(f"📈 Final stats: {frame_count} frames in {elapsed:.1f}s ({avg_fps:.1f} fps)")
        
        logging.info("🛑 Video stream stopped")

def stop_stream():
    """Stop video streaming"""
    global streaming
    
    with streaming_lock:
        if not streaming:
            logging.warning("⚠ Video stream is not currently running")
            return
        streaming = False
    
    logging.info("🛑 Stopping video stream...")

def get_stream_status():
    """Get current streaming status"""
    with streaming_lock:
        return streaming

def set_jpeg_quality(quality):
    """Set JPEG compression quality (1-100)"""
    global jpeg_quality
    
    if 1 <= quality <= 100:
        jpeg_quality = quality
        logging.info(f"📊 JPEG quality set to {quality}")
    else:
        logging.warning(f"⚠ Invalid quality value: {quality}. Must be 1-100")

# Test function for standalone testing
def test_camera():
    """Test camera functionality without streaming"""
    try:
        logging.info("🧪 Testing camera...")
        picam2 = Picamera2()
        
        config = picam2.create_preview_configuration(main={"size": (640, 480)})
        picam2.configure(config)
        picam2.start()
        
        # Capture a test frame
        frame = picam2.capture_array()
        logging.info(f"✓ Test capture successful: {frame.shape}")
        
        picam2.stop()
        picam2.close()
        
        return True
        
    except Exception as e:
        logging.error(f"✗ Camera test failed: {e}")
        return False

if __name__ == "__main__":
    # Test mode - run standalone
    logging.info("🚀 Running video stream in test mode")
    
    # Test camera first
    if not test_camera():
        logging.error("✗ Camera test failed, exiting")
        exit(1)
    
    try:
        # Start streaming
        stream_thread = threading.Thread(target=start_stream, daemon=True)
        stream_thread.start()
        
        # Let it run for 30 seconds
        time.sleep(30)
        
        # Stop streaming
        stop_stream()
        
        # Wait for thread to finish
        stream_thread.join(timeout=5)
        
        logging.info("✓ Test completed successfully")
        
    except KeyboardInterrupt:
        logging.info("⚠ Interrupted by user")
        stop_stream()
    except Exception as e:
        logging.error(f"✗ Test error: {e}")
        stop_stream()
