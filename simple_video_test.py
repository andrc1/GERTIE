#!/usr/bin/env python3
"""
Simple Video Streaming Test
Run this on your master Pi to test video reception without GUI complexity
"""

import socket
import time
import threading
from datetime import datetime

# Configuration from your new camera system
MASTER_IP = "192.168.0.200"
VIDEO_PORT = 5002
CONTROL_PORT = 5001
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

class SimpleVideoTest:
    def __init__(self):
        self.running = True
        self.video_stats = {}
        self.heartbeats = {}
        
    def heartbeat_listener(self):
        """Listen for heartbeats"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.bind(("0.0.0.0", HEARTBEAT_PORT))
            sock.settimeout(1.0)
            print(f"👂 Listening for heartbeats on port {HEARTBEAT_PORT}")
            
            while self.running:
                try:
                    data, addr = sock.recvfrom(1024)
                    ip = addr[0]
                    if data.decode().strip() == "HEARTBEAT":
                        self.heartbeats[ip] = time.time()
                        if ip not in self.video_stats:
                            print(f"💓 Heartbeat from {ip}")
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"Heartbeat error: {e}")
                    
            sock.close()
        except Exception as e:
            print(f"Failed to setup heartbeat listener: {e}")
    
    def video_receiver(self):
        """Receive and count video packets"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 262144)
            sock.bind(("0.0.0.0", VIDEO_PORT))
            sock.settimeout(1.0)
            print(f"📹 Listening for video on port {VIDEO_PORT}")
            
            while self.running:
                try:
                    data, addr = sock.recvfrom(65536)
                    ip = addr[0]
                    
                    if ip not in self.video_stats:
                        self.video_stats[ip] = {
                            'packets': 0,
                            'bytes': 0,
                            'first_packet': time.time(),
                            'last_packet': time.time()
                        }
                        print(f"📹 First video packet from {ip}")
                    
                    self.video_stats[ip]['packets'] += 1
                    self.video_stats[ip]['bytes'] += len(data)
                    self.video_stats[ip]['last_packet'] = time.time()
                    
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"Video receive error: {e}")
                    
            sock.close()
        except Exception as e:
            print(f"Failed to setup video receiver: {e}")
    
    def send_command(self, ip, command):
        """Send command to slave"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.sendto(command.encode(), (ip, CONTROL_PORT))
            sock.close()
            print(f"📤 Sent {command} to {ip}")
        except Exception as e:
            print(f"Failed to send {command} to {ip}: {e}")
    
    def print_stats(self):
        """Print statistics periodically"""
        while self.running:
            time.sleep(5)
            if not self.running:
                break
                
            print(f"\n📊 Status at {datetime.now().strftime('%H:%M:%S')}:")
            print(f"💓 Active heartbeats: {len(self.heartbeats)}")
            
            for ip, last_hb in self.heartbeats.items():
                alive = (time.time() - last_hb) < 10
                status = "🟢" if alive else "🔴"
                print(f"   {ip}: {status}")
            
            print(f"📹 Video streams: {len(self.video_stats)}")
            for ip, stats in self.video_stats.items():
                duration = time.time() - stats['first_packet']
                fps = stats['packets'] / duration if duration > 0 else 0
                mb = stats['bytes'] / (1024 * 1024)
                print(f"   {ip}: {stats['packets']} packets, {fps:.1f} fps, {mb:.1f} MB")
    
    def run_test(self, duration=60):
        """Run the video streaming test"""
        print("🚀 Starting Simple Video Streaming Test")
        print(f"Master IP: {MASTER_IP}")
        print(f"Test duration: {duration} seconds")
        print("-" * 50)
        
        # Start listeners
        heartbeat_thread = threading.Thread(target=self.heartbeat_listener, daemon=True)
        video_thread = threading.Thread(target=self.video_receiver, daemon=True)
        stats_thread = threading.Thread(target=self.print_stats, daemon=True)
        
        heartbeat_thread.start()
        video_thread.start()
        stats_thread.start()
        
        # Wait for heartbeats
        print("⏱️  Waiting 10 seconds for heartbeats...")
        time.sleep(10)
        
        if not self.heartbeats:
            print("❌ No heartbeats received. Check slave services.")
            return False
        
        print(f"✅ Found {len(self.heartbeats)} active slaves")
        
        # Send start stream commands
        print("📤 Sending START_STREAM commands...")
        for ip in self.heartbeats.keys():
            self.send_command(ip, "START_STREAM")
        
        # Run test
        start_time = time.time()
        try:
            while time.time() - start_time < duration:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n⚠️  Test interrupted by user")
        
        # Stop streams
        print("\n📤 Sending STOP_STREAM commands...")
        for ip in self.heartbeats.keys():
            self.send_command(ip, "STOP_STREAM")
        
        self.running = False
        time.sleep(2)  # Let threads finish
        
        # Final results
        print("\n" + "="*50)
        print("📋 FINAL RESULTS")
        print("="*50)
        
        if self.video_stats:
            print("✅ VIDEO STREAMING WORKING!")
            for ip, stats in self.video_stats.items():
                duration = stats['last_packet'] - stats['first_packet']
                fps = stats['packets'] / duration if duration > 0 else 0
                mb = stats['bytes'] / (1024 * 1024)
                print(f"📹 {ip}: {stats['packets']} packets, {fps:.1f} fps, {mb:.1f} MB")
            
            print("\n💡 If GUI still shows no video:")
            print("   - The issue is in GUI video display code")
            print("   - Check PIL/ImageTk imports and image processing")
            print("   - Verify GUI thread-safe updates")
            
        else:
            print("❌ NO VIDEO DATA RECEIVED")
            print("\n💡 Troubleshooting:")
            print("   - Check slave camera permissions")
            print("   - Verify picamera2 installation on slaves")
            print("   - Check slave logs for video streaming errors")
            print("   - Test camera with: libcamera-hello on slave")
        
        return len(self.video_stats) > 0

def main():
    """Main test function"""
    test = SimpleVideoTest()
    
    try:
        success = test.run_test(60)  # 60 second test
        if success:
            print("\n🎉 Video streaming test PASSED!")
            return 0
        else:
            print("\n❌ Video streaming test FAILED!")
            return 1
    except Exception as e:
        print(f"\n💥 Test error: {e}")
        return 1

if __name__ == "__main__":
    import sys
    sys.exit(main())
