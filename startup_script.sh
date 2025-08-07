#!/bin/bash

# Camera System Startup Script
# This script ensures proper directory setup and launches the GUI

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
log() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

# Find the camera system directory
find_camera_system_dir() {
    local possible_dirs=(
        "/Users/andrew1/Desktop/new camera system/camera_system_integrated_final"
        "/Users/andrew1/Desktop/camera_system_integrated_final/camera_system_integrated_final/camera_system_integrated_final"
        "/Users/andrew1/Desktop/camera_system_integrated_final"
        "./camera_system_integrated_final"
        "."
    )
    
    for dir in "${possible_dirs[@]}"; do
        if [ -d "$dir" ] && [ -f "$dir/shared/config.py" ] && [ -f "$dir/master/gui.py" ]; then
            echo "$dir"
            return 0
        fi
    done
    
    return 1
}

# Check Python requirements
check_python_requirements() {
    log "Checking Python requirements..."
    
    # Check if Python 3 is available
    if ! command -v python3 &> /dev/null; then
        error "Python 3 is not installed or not in PATH"
        return 1
    fi
    
    # Check required Python packages
    local required_packages=("tkinter" "PIL" "socket" "threading")
    local missing_packages=()
    
    for package in "${required_packages[@]}"; do
        if ! python3 -c "import $package" &> /dev/null; then
            if [ "$package" = "PIL" ]; then
                # PIL is part of Pillow
                if ! python3 -c "from PIL import Image" &> /dev/null; then
                    missing_packages+=("Pillow")
                fi
            else
                missing_packages+=("$package")
            fi
        fi
    done
    
    if [ ${#missing_packages[@]} -gt 0 ]; then
        error "Missing Python packages: ${missing_packages[*]}"
        log "Install with: pip3 install ${missing_packages[*]}"
        return 1
    fi
    
    success "All Python requirements satisfied"
    return 0
}

# Check network configuration
check_network_config() {
    log "Checking network configuration..."
    
    local config_file="$CAMERA_DIR/shared/config.py"
    if [ ! -f "$config_file" ]; then
        error "Configuration file not found: $config_file"
        return 1
    fi
    
    # Extract MASTER_IP from config
    local master_ip=$(python3 -c "
import sys
sys.path.insert(0, '$CAMERA_DIR')
from shared.config import MASTER_IP
print(MASTER_IP)
" 2>/dev/null)
    
    if [ -z "$master_ip" ]; then
        error "Could not read MASTER_IP from configuration"
        return 1
    fi
    
    log "Master IP configured as: $master_ip"
    
    # Check if the IP is reachable (basic test)
    if ping -c 1 -W 3 "$master_ip" &> /dev/null; then
        success "Master IP is reachable"
    else
        warning "Master IP may not be configured correctly or network is down"
        warning "This might be normal if running on a different network"
    fi
    
    return 0
}

# Start the GUI application
start_gui() {
    log "Starting Camera System GUI..."
    log "Project directory: $CAMERA_DIR"
    
    cd "$CAMERA_DIR" || {
        error "Failed to change to camera directory"
        return 1
    }
    
    # Set Python path to include the project directory
    export PYTHONPATH="$CAMERA_DIR:$PYTHONPATH"
    
    # Launch the GUI
    if [ -f "master/gui.py" ]; then
        log "Launching GUI from master/gui.py"
        python3 master/gui.py
    elif [ -f "gui.py" ]; then
        log "Launching GUI from gui.py"
        python3 gui.py
    else
        error "GUI script not found"
        return 1
    fi
}

# Test mode - run diagnostics instead of GUI
run_diagnostics() {
    log "Running camera system diagnostics..."
    
    cd "$CAMERA_DIR" || {
        error "Failed to change to camera directory"
        return 1
    }
    
    # Check if diagnostics script exists
    if [ -f "camera_diagnostics.py" ]; then
        python3 camera_diagnostics.py
    else
        # Create and run a simple diagnostic
        python3 -c "
import sys
sys.path.insert(0, '$CAMERA_DIR')

try:
    from shared.config import MASTER_IP, VIDEO_PORT, CONTROL_PORT, HEARTBEAT_PORT, SLAVES
    print('✓ Configuration loaded successfully')
    print(f'  Master IP: {MASTER_IP}')
    print(f'  Video Port: {VIDEO_PORT}')
    print(f'  Control Port: {CONTROL_PORT}')
    print(f'  Heartbeat Port: {HEARTBEAT_PORT}')
    print(f'  Configured Slaves: {len(SLAVES)}')
    
    import socket
    import time
    
    # Test port binding
    ports = [(VIDEO_PORT, 'Video'), (CONTROL_PORT, 'Control'), (HEARTBEAT_PORT, 'Heartbeat')]
    for port, name in ports:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            sock.bind(('0.0.0.0', port))
            sock.close()
            print(f'✓ Can bind to {name} port {port}')
        except Exception as e:
            print(f'✗ Cannot bind to {name} port {port}: {e}')
    
    print('\n✓ Basic diagnostics completed')
    
except Exception as e:
    print(f'✗ Configuration error: {e}')
    sys.exit(1)
"
    fi
}

# Display usage information
usage() {
    echo "Camera System Startup Script"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -h, --help       Show this help message"
    echo "  -t, --test       Run diagnostics instead of starting GUI"
    echo "  -d, --dir DIR    Specify camera system directory"
    echo "  -v, --verbose    Enable verbose output"
    echo ""
    echo "Examples:"
    echo "  $0               Start the camera system GUI"
    echo "  $0 --test        Run system diagnostics"
    echo "  $0 --dir /path   Use specific directory"
}

# Main function
main() {
    local test_mode=false
    local verbose=false
    local specified_dir=""
    
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -h|--help)
                usage
                exit 0
                ;;
            -t|--test)
                test_mode=true
                shift
                ;;
            -d|--dir)
                specified_dir="$2"
                shift 2
                ;;
            -v|--verbose)
                verbose=true
                shift
                ;;
            *)
                error "Unknown option: $1"
                usage
                exit 1
                ;;
        esac
    done
    
    # Print header
    echo "=========================================="
    echo "🚀 CAMERA SYSTEM STARTUP"
    echo "=========================================="
    
    # Find camera system directory
    if [ -n "$specified_dir" ]; then
        if [ -d "$specified_dir" ] && [ -f "$specified_dir/shared/config.py" ]; then
            CAMERA_DIR="$specified_dir"
            success "Using specified directory: $CAMERA_DIR"
        else
            error "Specified directory is invalid: $specified_dir"
            exit 1
        fi
    else
        CAMERA_DIR=$(find_camera_system_dir)
        if [ $? -eq 0 ]; then
            success "Found camera system directory: $CAMERA_DIR"
        else
            error "Camera system directory not found!"
            error "Make sure you have the camera_system_integrated_final directory"
            error "with shared/config.py and master/gui.py files"
            exit 1
        fi
    fi
    
    # Check Python requirements
    if ! check_python_requirements; then
        exit 1
    fi
    
    # Check network configuration
    if ! check_network_config; then
        warning "Network configuration issues detected, but continuing..."
    fi
    
    # Run in test mode or start GUI
    if [ "$test_mode" = true ]; then
        run_diagnostics
    else
        start_gui
    fi
    
    success "Startup script completed"
}

# Handle script interruption
trap 'echo -e "\n${YELLOW}Startup interrupted${NC}"; exit 1' INT

# Run main function with all arguments
main "$@"
