#!/usr/bin/env python3
"""
Configuration Test Script
Run this to test if your configuration is properly accessible
"""

import os
import sys
from pathlib import Path

def find_project_root():
    """Find the camera system project root directory"""
    possible_locations = [
        "/Users/andrew1/Desktop/new camera system/camera_system_integrated_final",
        "/Users/andrew1/Desktop/camera_system_integrated_final/camera_system_integrated_final/camera_system_integrated_final",
        "/Users/andrew1/Desktop/camera_system_integrated_final",
        ".",
        "..",
        "../..",
    ]
    
    for location in possible_locations:
        path = Path(location).resolve()
        config_file = path / "shared" / "config.py"
        gui_file = path / "master" / "gui.py"
        
        if config_file.exists() and gui_file.exists():
            return str(path)
    
    return None

def test_configuration():
    """Test loading the configuration"""
    print("🔍 Testing Camera System Configuration")
    print("=" * 50)
    
    # Find project root
    project_root = find_project_root()
    if not project_root:
        print("❌ Project directory not found!")
        print("Expected to find:")
        print("  - shared/config.py")
        print("  - master/gui.py")
        return False
    
    print(f"✅ Found project root: {project_root}")
    
    # Add to Python path
    if project_root not in sys.path:
        sys.path.insert(0, project_root)
        print(f"✅ Added to Python path: {project_root}")
    
    # Test importing configuration
    try:
        from shared.config import MASTER_IP, CONTROL_PORT, VIDEO_PORT, STILL_PORT, HEARTBEAT_PORT, SLAVES, IMAGE_DIR
        print("✅ Successfully imported configuration!")
        
        print(f"\n📋 Configuration Details:")
        print(f"  Master IP: {MASTER_IP}")
        print(f"  Video Port: {VIDEO_PORT}")
        print(f"  Control Port: {CONTROL_PORT}")
        print(f"  Heartbeat Port: {HEARTBEAT_PORT}")
        print(f"  Still Port: {STILL_PORT}")
        print(f"  Image Directory: {IMAGE_DIR}")
        print(f"  Number of Slaves: {len(SLAVES)}")
        
        print(f"\n👥 Configured Slaves:")
        for name, config in SLAVES.items():
            print(f"  {name}: {config['ip']}")
        
        return True, project_root
        
    except ImportError as e:
        print(f"❌ Failed to import configuration: {e}")
        
        # Check if files exist
        config_path = Path(project_root) / "shared" / "config.py"
        if config_path.exists():
            print(f"✅ Config file exists: {config_path}")
            try:
                with open(config_path, 'r') as f:
                    content = f.read()
                    if 'MASTER_IP' in content:
                        print("✅ Config file contains MASTER_IP")
                    else:
                        print("❌ Config file missing MASTER_IP")
            except Exception as e:
                print(f"❌ Cannot read config file: {e}")
        else:
            print(f"❌ Config file not found: {config_path}")
        
        return False, project_root
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return False, project_root

def test_network_ports():
    """Test if network ports are available"""
    print(f"\n🌐 Testing Network Ports")
    print("-" * 30)
    
    try:
        from shared.config import VIDEO_PORT, CONTROL_PORT, HEARTBEAT_PORT, STILL_PORT
        
        import socket
        ports_to_test = [
            (VIDEO_PORT, "Video (UDP)"),
            (CONTROL_PORT, "Control (UDP)"),
            (HEARTBEAT_PORT, "Heartbeat (UDP)"),
            (STILL_PORT, "Still Images (TCP)")
        ]
        
        for port, description in ports_to_test:
            try:
                if "TCP" in description:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                else:
                    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                
                sock.bind(("0.0.0.0", port))
                sock.close()
                print(f"  ✅ Port {port} ({description}): Available")
            except Exception as e:
                print(f"  ❌ Port {port} ({description}): {e}")
        
    except ImportError:
        print("❌ Cannot test ports - configuration not loaded")

def test_gui_imports():
    """Test GUI-related imports"""
    print(f"\n🖥️  Testing GUI Dependencies")
    print("-" * 30)
    
    required_modules = [
        ("tkinter", "Tkinter GUI framework"),
        ("PIL", "Python Imaging Library (Pillow)"),
        ("socket", "Network communication"),
        ("threading", "Multi-threading support")
    ]
    
    for module_name, description in required_modules:
        try:
            if module_name == "PIL":
                from PIL import Image, ImageTk
                print(f"  ✅ {description}: Available")
            else:
                __import__(module_name)
                print(f"  ✅ {description}: Available")
        except ImportError as e:
            print(f"  ❌ {description}: Missing ({e})")
            if module_name == "PIL":
                print(f"     Install with: pip3 install Pillow")

def create_launch_script(project_root):
    """Create a launch script with correct paths"""
    launch_script = f'''#!/usr/bin/env python3
"""
Auto-generated launch script for Camera System GUI
"""

import os
import sys
from pathlib import Path

# Set project root
PROJECT_ROOT = "{project_root}"
sys.path.insert(0, PROJECT_ROOT)

# Change to project directory
os.chdir(PROJECT_ROOT)

# Import and launch GUI
try:
    from master.gui import launch_gui
    launch_gui()
except ImportError as e:
    print(f"Import error: {{e}}")
    print(f"Project root: {{PROJECT_ROOT}}")
    print(f"Current directory: {{os.getcwd()}}")
    print(f"Python path: {{sys.path}}")
    sys.exit(1)
'''
    
    script_path = Path(project_root) / "launch_gui.py"
    try:
        with open(script_path, 'w') as f:
            f.write(launch_script)
        os.chmod(script_path, 0o755)
        print(f"\n📝 Created launch script: {script_path}")
        print(f"   Run with: python3 {script_path}")
        return str(script_path)
    except Exception as e:
        print(f"❌ Failed to create launch script: {e}")
        return None

def main():
    """Main function"""
    print("🚀 Camera System Configuration Test")
    print("=" * 50)
    
    # Test configuration loading
    config_ok, project_root = test_configuration()
    
    if config_ok:
        # Test network ports
        test_network_ports()
        
        # Test GUI dependencies
        test_gui_imports()
        
        # Create launch script
        launch_script = create_launch_script(project_root)
        
        print(f"\n✅ Configuration test completed successfully!")
        print(f"\n🚀 To start the GUI:")
        if launch_script:
            print(f"   python3 {launch_script}")
        else:
            print(f"   cd '{project_root}'")
            print(f"   python3 master/gui.py")
        
        print(f"\n🔧 To run diagnostics:")
        print(f"   cd '{project_root}'")
        print(f"   python3 -c \"import sys; sys.path.insert(0, '.'); exec(open('camera_diagnostics.py').read())\"")
        
    else:
        print(f"\n❌ Configuration test failed!")
        print(f"Please check:")
        print(f"  1. Project directory structure")
        print(f"  2. shared/config.py file exists and is readable")
        print(f"  3. Python path configuration")
        
        if project_root:
            print(f"\nFound project at: {project_root}")
            config_file = Path(project_root) / "shared" / "config.py"
            if config_file.exists():
                print(f"Config file exists but import failed")
                print(f"Check for syntax errors in: {config_file}")
    
    return config_ok

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
