#!/usr/bin/env python3
"""
Comprehensive Camera System Diagnostic Tool
Run this on your master Raspberry Pi to diagnose video streaming issues
"""

import socket
import sys
import time
import threading
import logging
import subprocess
import os
from datetime import datetime

# Try to import from your config
try:
    from shared.config import MASTER_IP, CONTROL_PORT, VIDEO_PORT, STILL_PORT, HEARTBEAT_PORT, SLAVES
    print("✓ Successfully loaded shared configuration")
except ImportError:
    print("✗ Could not import shared.config, using defaults")
    MASTER_IP = "192.168.0.200"
    CONTROL_PORT = 5001
    VIDEO_PORT = 5002
    STILL_PORT = 6000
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

# Setup enhanced logging
logging.basicConfig(
    level=logging.DEBUG,
    format='[%(asctime)s] %(levelname)s: %(message)s',
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler('camera_diagnostics.log')
    ]
)

SLAVE_IPS = [s["ip"] for s in SLAVES.values()]

class CameraDiagnostics:
    def __init__(self):
        self.test_results = {}
        self.video_data_received = {}
        self.heartbeats_received = {}
        
    def print_header(self):
        """Print diagnostic header"""
        print("\n" + "="*80)
        print("🔧 CAMERA SYSTEM COMPREHENSIVE DIAGNOSTICS")
        print("="*80)
        print(f"📍 Master IP: {MASTER_IP}")
        print(f"🎥 Video Port: {VIDEO_PORT}")
        print(f"🔧 Control Port: {CONTROL_PORT}")
        print(f"💓 Heartbeat Port: {HEARTBEAT_PORT}")
        print(f"📸 Still Port: {STILL_PORT}")
        print(f"👥 Configured Slaves: {len(SLAVES)}")
        print(f"🕒 Test Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("="*80)

    def test_network_interface(self):
        """Test if master IP is properly configured"""
        print("\n🔍 Step 1: Network Interface Test")
        print("-" * 40)
        
        try:
            # Get local IP addresses
            result = subprocess.run(['hostname', '-I'], capture_output=True, text=True, timeout=5)
            local_ips = result.stdout.strip().split()
            print(f"📍 Local IP addresses: {local_ips}")
            
            if MASTER_IP in local_ips:
                print(f"✓ Master IP {MASTER_IP} is correctly configured")
                self.test_results['network_interface'] = True
                return True
            else:
                print(f"✗ Master IP {MASTER_IP} NOT found in local interfaces!")
                print(f"💡 Available IPs: {local_ips}")
                print(f"💡 Fix: Update MASTER_IP in shared/config.py or configure network")
                self.test_results['network_interface'] = False
                return False
                
        except Exception as e:
            print(f"✗ Error checking network interface: {e}")
            self.test_results['network_interface'] = False
            return False

    def test_port_binding(self):
        """Test if all required ports can be bound"""
        print("\n🔍 Step 2: Port Binding Test")
        print("-" * 40)
        
        ports_to_test = [
            (VIDEO_PORT, "Video"),
            (CONTROL_PORT, "Control"),
            (HEARTBEAT_PORT, "Heartbeat"),
            (STILL_PORT, "Still")
        ]
        
        all_ports_ok = True
        
        for port, name in ports_to_test:
            try:
                # Test UDP ports
                if name in ["Video", "Control", "Heartbeat"]:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                else:  # TCP for still images
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                
                sock.bind(("0.0.0.0", port))
                print(f"✓ Can bind to {name} port {port}")
                sock.close()
                
            except Exception as e:
                print(f"✗ Cannot bind to {name} port {port}: {e}")
                all_ports_ok = False
        
        self.test_results['port_binding'] = all_ports_ok
        
        if not all_ports_ok:
            print("\n💡 Port binding issues detected:")
            print("   - Check if other processes are using these ports")
            print("   - Try: sudo netstat -tulpn | grep :[PORT]")
            print("   - Stop conflicting services or change port numbers")
        
        return all_ports_ok

    def test_slave_connectivity(self):
        """Test network connectivity to each slave"""
        print("\n🔍 Step 3: Slave Connectivity Test")
        print("-" * 40)
        
        reachable_slaves = []
        
        for name, config in SLAVES.items():
            ip = config["ip"]
            print(f"\n🔍 Testing {name} ({ip})...")
            
            # Test 1: Ping
            ping_ok = False
            try:
                result = subprocess.run(['ping', '-c', '1', '-W', '3', ip], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    print(f"  ✓ Ping successful")
                    ping_ok = True
                else:
                    print(f"  ✗ Ping failed")
            except Exception as e:
                print(f"  ✗ Ping error: {e}")
            
            # Test 2: Control port connectivity
            control_ok = False
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                sock.settimeout(3)
                sock.sendto(b"PING_TEST", (ip, CONTROL_PORT))
                print(f"  ✓ Can send to control port {CONTROL_PORT}")
                sock.close()
                control_ok = True
            except Exception as e:
                print(f"  ✗ Control port test failed: {e}")
            
            # Test 3: Port scan for common services
            print(f"  🔍 Scanning common ports...")
            open_ports = []
            test_ports = [22, 80, 5001, 5002, 5003, 6000]  # SSH, HTTP, and camera ports
            
            for port in test_ports:
                try:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.settimeout(1)
                    result = sock.connect_ex((ip, port))
                    if result == 0:
                        open_ports.append(port)
                    sock.close()
                except:
                    pass
            
            if open_ports:
                print(f"  📂 Open ports: {open_ports}")
            else:
                print(f"  🔒 No common ports open")
            
            # Overall status
            if ping_ok:
                reachable_slaves.append((name, ip))
                print(f"  ✅ {name} is reachable")
            else:
                print(f"  ❌ {name} is not reachable")
        
        self.test_results['slave_connectivity'] = len(reachable_slaves)
        print(f"\n📊 Summary: {len(reachable_slaves)}/{len(SLAVES)} slaves reachable")
        
        if len(reachable_slaves) == 0:
            print("\n💡 No slaves reachable - check:")
            print("   - Slave devices are powered on and connected to network")
            print("   - IP addresses in config match actual slave IPs")
            print("   - Network connectivity (same subnet, no firewall issues)")
            print("   - Slave services are running")
        
        return reachable_slaves

    def test_heartbeat_reception(self, timeout=15):
        """Test heartbeat reception from slaves"""
        print(f"\n🔍 Step 4: Heartbeat Reception Test ({timeout}s)")
        print("-" * 40)
        
        heartbeats_received = {}
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.bind(("0.0.0.0", HEARTBEAT_PORT))
            sock.settimeout(1.0)  # 1 second timeout for non-blocking
            
            print(f"👂 Listening for heartbeats on port {HEARTBEAT_PORT}...")
            
            start_time = time.time()
            last_update = start_time
            
            while time.time() - start_time < timeout:
                try:
                    data, addr = sock.recvfrom(1024)
                    ip = addr[0]
                    message = data.decode().strip()
                    
                    if message == "HEARTBEAT":
                        if ip not in heartbeats_received:
                            heartbeats_received[ip] = 0
                            print(f"💓 First heartbeat from {ip}")
                        heartbeats_received[ip] += 1
                        
                        # Update progress every 3 seconds
                        if time.time() - last_update >= 3:
                            remaining = timeout - (time.time() - start_time)
                            print(f"⏱️  {remaining:.0f}s remaining... {len(heartbeats_received)} unique sources")
                            last_update = time.time()
                    else:
                        print(f"📨 Unknown message from {ip}: {message}")
                        
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"✗ Error receiving heartbeat: {e}")
                    
            sock.close()
            
        except Exception as e:
            print(f"✗ Error setting up heartbeat listener: {e}")
            return False
        
        # Results summary
        print(f"\n📊 Heartbeat Results:")
        if heartbeats_received:
            for ip, count in heartbeats_received.items():
                slave_name = self.find_slave_name(ip)
                print(f"  💓 {slave_name} ({ip}): {count} heartbeats")
            
            self.test_results['heartbeat_reception'] = len(heartbeats_received)
            self.heartbeats_received = heartbeats_received
            print(f"✅ Received heartbeats from {len(heartbeats_received)} slaves")
            return True
        else:
            print("❌ No heartbeats received")
            print("\n💡 Troubleshooting heartbeat issues:")
            print("   - Check slave services are running: sudo systemctl status camera_slave")
            print("   - Check slave logs: journalctl -u camera_slave -f")
            print("   - Verify slaves can reach master IP")
            print("   - Check firewall settings on master and slaves")
            
            self.test_results['heartbeat_reception'] = 0
            return False

    def test_video_reception(self, duration=20):
        """Test video data reception"""
        print(f"\n🔍 Step 5: Video Reception Test ({duration}s)")
        print("-" * 40)
        
        # First, send START_STREAM commands to slaves with heartbeats
        if hasattr(self, 'heartbeats_received') and self.heartbeats_received:
            print("📤 Sending START_STREAM commands to active slaves...")
            for ip in self.heartbeats_received.keys():
                try:
                    cmd_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    cmd_sock.sendto(b"START_STREAM", (ip, CONTROL_PORT))
                    cmd_sock.close()
                    slave_name = self.find_slave_name(ip)
                    print(f"  📤 Sent START_STREAM to {slave_name} ({ip})")
                except Exception as e:
                    print(f"  ✗ Failed to send START_STREAM to {ip}: {e}")
            
            print("⏱️  Waiting 3 seconds for streams to start...")
            time.sleep(3)
        
        video_data = {}
        
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, 262144)  # 256KB buffer
            sock.bind(("0.0.0.0", VIDEO_PORT))
            sock.settimeout(1.0)
            
            print(f"📹 Listening for video data on port {VIDEO_PORT}...")
            
            start_time = time.time()
            last_update = start_time
            total_bytes = 0
            
            while time.time() - start_time < duration:
                try:
                    data, addr = sock.recvfrom(65536)
                    ip = addr[0]
                    
                    if ip not in video_data:
                        video_data[ip] = {
                            'packets': 0,
                            'bytes': 0,
                            'first_packet': time.time(),
                            'last_packet': time.time()
                        }
                        slave_name = self.find_slave_name(ip)
                        print(f"📹 First video packet from {slave_name} ({ip})")
                    
                    video_data[ip]['packets'] += 1
                    video_data[ip]['bytes'] += len(data)
                    video_data[ip]['last_packet'] = time.time()
                    total_bytes += len(data)
                    
                    # Progress update every 5 seconds
                    if time.time() - last_update >= 5:
                        remaining = duration - (time.time() - start_time)
                        mb_received = total_bytes / (1024 * 1024)
                        print(f"⏱️  {remaining:.0f}s remaining... {len(video_data)} sources, {mb_received:.1f}MB received")
                        last_update = time.time()
                        
                except socket.timeout:
                    continue
                except Exception as e:
                    print(f"✗ Error receiving video data: {e}")
                    
            sock.close()
            
        except Exception as e:
            print(f"✗ Error setting up video receiver: {e}")
            return False
        
        # Send STOP_STREAM commands
        if hasattr(self, 'heartbeats_received') and self.heartbeats_received:
            print("\n📤 Sending STOP_STREAM commands...")
            for ip in self.heartbeats_received.keys():
                try:
                    cmd_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    cmd_sock.sendto(b"STOP_STREAM", (ip, CONTROL_PORT))
                    cmd_sock.close()
                except:
                    pass
        
        # Results analysis
        print(f"\n📊 Video Reception Results:")
        if video_data:
            for ip, stats in video_data.items():
                slave_name = self.find_slave_name(ip)
                duration_received = stats['last_packet'] - stats['first_packet']
                fps = stats['packets'] / duration_received if duration_received > 0 else 0
                mbps = (stats['bytes'] / (1024 * 1024)) / duration_received if duration_received > 0 else 0
                
                print(f"  📹 {slave_name} ({ip}):")
                print(f"      Packets: {stats['packets']}")
                print(f"      Data: {stats['bytes'] / (1024 * 1024):.2f} MB")
                print(f"      FPS: {fps:.1f}")
                print(f"      Data rate: {mbps:.2f} MB/s")
            
            self.test_results['video_reception'] = len(video_data)
            self.video_data_received = video_data
            print(f"✅ Received video data from {len(video_data)} slaves")
            return True
        else:
            print("❌ No video data received")
            print("\n💡 Troubleshooting video streaming issues:")
            print("   - Verify slaves received START_STREAM command")
            print("   - Check camera permissions on slaves")
            print("   - Check slave video streaming logs")
            print("   - Verify picamera2 is properly installed on slaves")
            print("   - Check network bandwidth and packet loss")
            
            self.test_results['video_reception'] = 0
            return False

    def test_still_image_reception(self):
        """Test still image capture and reception"""
        print(f"\n🔍 Step 6: Still Image Reception Test")
        print("-" * 40)
        
        if not hasattr(self, 'heartbeats_received') or not self.heartbeats_received:
            print("⚠️  Skipping still image test - no active slaves detected")
            return False
        
        # Setup still image server
        still_images = {}
        
        def still_server():
            try:
                server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                server.bind(("0.0.0.0", STILL_PORT))
                server.listen(5)
                server.settimeout(20)  # 20 second timeout
                
                print(f"📸 Still image server listening on port {STILL_PORT}")
                
                while True:
                    try:
                        conn, addr = server.accept()
                        ip = addr[0]
                        
                        print(f"📸 Still image connection from {ip}")
                        
                        # Receive image data
                        data = b""
                        conn.settimeout(10)
                        
                        while True:
                            chunk = conn.recv(4096)
                            if not chunk:
                                break
                            data += chunk
                        
                        conn.close()
                        
                        if data:
                            slave_name = self.find_slave_name(ip)
                            still_images[ip] = {
                                'size': len(data),
                                'slave_name': slave_name,
                                'timestamp': time.time()
                            }
                            print(f"✅ Received still image from {slave_name}: {len(data)} bytes")
                        
                    except socket.timeout:
                        break
                    except Exception as e:
                        print(f"✗ Still server error: {e}")
                        
                server.close()
                
            except Exception as e:
                print(f"✗ Error setting up still server: {e}")
        
        # Start server in background
        server_thread = threading.Thread(target=still_server, daemon=True)
        server_thread.start()
        
        time.sleep(1)  # Let server start
        
        # Send capture commands
        print("📤 Sending CAPTURE_STILL commands to active slaves...")
        for ip in list(self.heartbeats_received.keys())[:2]:  # Test with first 2 slaves
            try:
                cmd_sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                cmd_sock.sendto(b"CAPTURE_STILL", (ip, CONTROL_PORT))
                cmd_sock.close()
                slave_name = self.find_slave_name(ip)
                print(f"  📤 Sent CAPTURE_STILL to {slave_name} ({ip})")
            except Exception as e:
                print(f"  ✗ Failed to send CAPTURE_STILL to {ip}: {e}")
        
        # Wait for responses
        print("⏱️  Waiting up to 15 seconds for still images...")
        server_thread.join(timeout=15)
        
        # Results
        if still_images:
            print(f"\n📊 Still Image Results:")
            for ip, info in still_images.items():
                print(f"  📸 {info['slave_name']} ({ip}): {info['size']/1024:.1f} KB")
            
            self.test_results['still_reception'] = len(still_images)
            print(f"✅ Received still images from {len(still_images)} slaves")
            return True
        else:
            print("❌ No still images received")
            print("\n💡 Troubleshooting still image issues:")
            print("   - Check libcamera-still is installed on slaves")
            print("   - Verify camera permissions on slaves")
            print("   - Check slave still capture logs")
            
            self.test_results['still_reception'] = 0
            return False

    def find_slave_name(self, ip):
        """Find slave name by IP address"""
        for name, config in SLAVES.items():
            if config["ip"] == ip:
                return name
        return f"unknown_{ip}"

    def generate_report(self):
        """Generate comprehensive diagnostic report"""
        print("\n" + "="*80)
        print("📋 DIAGNOSTIC REPORT")
        print("="*80)
        
        print(f"🕒 Test completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"📍 Master IP: {MASTER_IP}")
        
        # Overall status
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        print(f"\n📊 Overall Status: {passed_tests}/{total_tests} tests passed")
        
        # Detailed results
        print(f"\n📋 Detailed Results:")
        test_names = {
            'network_interface': 'Network Interface Configuration',
            'port_binding': 'Port Binding',
            'slave_connectivity': 'Slave Connectivity', 
            'heartbeat_reception': 'Heartbeat Reception',
            'video_reception': 'Video Reception',
            'still_reception': 'Still Image Reception'
        }
        
        for test_key, test_name in test_names.items():
            if test_key in self.test_results:
                result = self.test_results[test_key]
                if isinstance(result, bool):
                    status = "✅ PASS" if result else "❌ FAIL"
                else:
                    status = f"✅ {result}" if result > 0 else "❌ 0"
                print(f"  {test_name}: {status}")
        
        # Recommendations
        print(f"\n💡 Recommendations:")
        
        if not self.test_results.get('network_interface', False):
            print("  🔧 Fix network interface configuration first")
        elif not self.test_results.get('port_binding', False):
            print("  🔧 Resolve port binding conflicts")
        elif self.test_results.get('slave_connectivity', 0) == 0:
            print("  🔧 Check slave device connectivity and power")
        elif self.test_results.get('heartbeat_reception', 0) == 0:
            print("  🔧 Start slave services and check firewall")
        elif self.test_results.get('video_reception', 0) == 0:
            print("  🔧 Debug slave video streaming configuration")
        else:
            print("  🎉 System appears to be working correctly!")
            print("  🔧 If GUI still shows no video, check GUI video display code")
        
        # Log file info
        print(f"\n📄 Detailed logs saved to: camera_diagnostics.log")
        
        print("="*80)

    def run_all_tests(self):
        """Run all diagnostic tests"""
        self.print_header()
        
        # Run tests in order
        if not self.test_network_interface():
            print("🛑 Critical error: Network interface not configured correctly")
            self.generate_report()
            return False
        
        if not self.test_port_binding():
            print("🛑 Critical error: Cannot bind to required ports")
            self.generate_report()
            return False
        
        reachable_slaves = self.test_slave_connectivity()
        if not reachable_slaves:
            print("🛑 Critical error: No slaves are reachable")
            self.generate_report()
            return False
        
        if not self.test_heartbeat_reception():
            print("⚠️  Warning: No heartbeats received, but continuing tests...")
        
        self.test_video_reception()
        self.test_still_image_reception()
        
        self.generate_report()
        return True

def main():
    """Main diagnostic function"""
    print("🚀 Starting Camera System Diagnostics...")
    
    # Check if running as root (may be needed for some network operations)
    if os.geteuid() != 0:
        print("⚠️  Note: Running as non-root user. Some tests may be limited.")
    
    diagnostics = CameraDiagnostics()
    success = diagnostics.run_all_tests()
    
    if success:
        print("\n🎉 Diagnostics completed successfully!")
        return 0
    else:
        print("\n❌ Diagnostics found critical issues that need to be resolved.")
        return 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n⚠️  Diagnostics interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Unexpected error during diagnostics: {e}")
        logging.exception("Unexpected error in diagnostics")
        sys.exit(1)