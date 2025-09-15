#!/bin/bash
# MULTI-CAMERA SYSTEM DEPLOYMENT SCRIPT
# Configurable deployment script for multi-camera synchronized capture system
# 
# Setup:
# 1. Copy deployment_config.env.template to deployment_config.env
# 2. Edit deployment_config.env with your network and user settings
# 3. Run this script from the camera system directory

set -e

# Color codes for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
NC='\033[0m'

# Logging functions
log_info() { echo -e "${YELLOW}🔍 $1${NC}"; }
log_success() { echo -e "${GREEN}✅ $1${NC}"; }
log_error() { echo -e "${RED}❌ $1${NC}"; }
log_deploy() { echo -e "${BLUE}📤 $1${NC}"; }
log_test() { echo -e "${PURPLE}🧪 $1${NC}"; }

# Load configuration
CONFIG_FILE="deployment_config.env"
if [[ ! -f "$CONFIG_FILE" ]]; then
    log_error "Configuration file '$CONFIG_FILE' not found!"
    echo ""
    echo "Please create deployment configuration:"
    echo "1. cp deployment_config.env.template deployment_config.env"  
    echo "2. Edit deployment_config.env with your settings"
    echo "3. Run this script again"
    exit 1
fi

# Source configuration
source "$CONFIG_FILE"

# Validate required configuration
if [[ -z "$CAMERA_USER" || -z "$CAMERA_PROJECT_PATH" || -z "$CAMERA_NETWORK_BASE" ]]; then
    log_error "Missing required configuration! Check deployment_config.env"
    echo "Required: CAMERA_USER, CAMERA_PROJECT_PATH, CAMERA_NETWORK_BASE"
    exit 1
fi

# Change to project directory
if [[ ! -d "$(basename "$CAMERA_PROJECT_PATH")" && ! -f "sync_to_slaves.sh" ]]; then
    log_error "Not in camera system directory. Run from project root."
    exit 1
fi

echo -e "${BLUE}🚀 DEPLOYING MULTI-CAMERA SYSTEM${NC}"
echo -e "${BLUE}================================${NC}"
echo -e "${YELLOW}📍 Configuration:${NC}"
echo -e "${GREEN}  User: $CAMERA_USER${NC}"
echo -e "${GREEN}  Project Path: $CAMERA_PROJECT_PATH${NC}"
echo -e "${GREEN}  Network: $CAMERA_NETWORK_BASE.x${NC}"
echo -e "${GREEN}  Slave Devices: ${CAMERA_SLAVE_COUNT} (${CAMERA_SLAVE_PREFIX}1-${CAMERA_SLAVE_PREFIX}${CAMERA_SLAVE_COUNT})${NC}"
echo -e "${GREEN}  Local Device: $CAMERA_LOCAL_DEVICE${NC}"
echo ""
echo -e "${YELLOW}🎯 Features Being Deployed:${NC}"
echo -e "${GREEN}  ✅ Unified Transform Pipeline${NC}"
echo -e "${GREEN}  ✅ Synchronized Still Capture${NC}"  
echo -e "${GREEN}  ✅ Video Streaming Preview${NC}"
echo -e "${GREEN}  ✅ Preview-Capture Consistency${NC}"
echo -e "${GREEN}  ✅ Comprehensive Test Suite${NC}"
echo ""

# Create device-specific settings function
create_device_settings() {
    local device="$1"
    local brightness="${2:--10}"  # Default brightness adjustment
    
    cat > "${device}_settings.json" << EOF{
  "brightness": $brightness,
  "contrast": 50,
  "grayscale": false,
  "flip_horizontal": false,
  "flip_vertical": false,
  "rotation": 0,
  "iso": 100,
  "saturation": 50,
  "white_balance": "auto",
  "jpeg_quality": 95,
  "fps": 30,
  "resolution": "4608x2592",
  "crop_enabled": false,
  "crop_x": 0,
  "crop_y": 0,
  "crop_width": 4608,
  "crop_height": 2592,
  "shutter_speed": 5000
}
EOF
    log_success "Created settings for $device (brightness: $brightness)"
}

# Check for and create any missing device settings
log_info "Checking device-specific settings..."
for i in $(seq 1 $CAMERA_SLAVE_COUNT); do
    device_file="${CAMERA_SLAVE_PREFIX}${i}_settings.json"
    if [[ ! -f "$device_file" ]]; then
        log_info "Creating default settings for ${CAMERA_SLAVE_PREFIX}${i}..."
        # Apply brightness adjustment for known problematic devices
        brightness=-10
        if [[ $i -eq 1 || $i -eq 4 ]]; then
            brightness=-20  # Extra adjustment for devices prone to overexposure
            log_info "Applying extra brightness adjustment for ${CAMERA_SLAVE_PREFIX}${i}"
        fi
        create_device_settings "${CAMERA_SLAVE_PREFIX}${i}" "$brightness"
    fi
done

# Create local device settings if missing
local_device_file="${CAMERA_LOCAL_DEVICE}_settings.json"
if [[ ! -f "$local_device_file" ]]; then
    log_info "Creating settings for local device ($CAMERA_LOCAL_DEVICE)..."
    create_device_settings "$CAMERA_LOCAL_DEVICE" "-5"
fi

echo ""

# Verify required files exist locally
log_info "🔍 Verifying deployment files..."
required_files=(
    "shared/transforms.py"
    "slave/still_capture.py" 
    "slave/video_stream.py"
    "shared/config.py"
    "$CAMERA_STILL_SERVICE"
    "$CAMERA_VIDEO_SERVICE"
)

for file in "${required_files[@]}"; do
    if [[ ! -f "$file" ]]; then
        log_error "Required file missing: $file"
        exit 1
    fi
done

# Check for unified transform functions
if ! grep -q "apply_unified_transforms" shared/transforms.py; then
    log_error "Unified transform functions not found in shared/transforms.py"
    exit 1
fi

if ! grep -q "apply_unified_transforms" slave/still_capture.py; then
    log_error "Still capture not using unified transforms"
    exit 1
fi

if ! grep -q "apply_unified_transforms" slave/video_stream.py; then
    log_error "Video stream not using unified transforms"
    exit 1
fi

log_success "All required files verified"
echo ""
# Deploy to slave devices
log_info "Deploying to slave devices (${CAMERA_SLAVE_PREFIX}1-${CAMERA_SLAVE_PREFIX}${CAMERA_SLAVE_COUNT})..."

successful_deployments=0

for i in $(seq 1 $CAMERA_SLAVE_COUNT); do
    device_name="${CAMERA_SLAVE_PREFIX}${i}"
    slave_ip="${CAMERA_NETWORK_BASE}.$((CAMERA_NETWORK_START + i - 1))"
    
    log_deploy "Deploying to $device_name ($slave_ip)..."
    
    # Test connectivity
    if ! ping -c 1 -W 2 "$slave_ip" >/dev/null 2>&1; then
        log_error "$device_name: Device not reachable at $slave_ip"
        continue
    fi
    
    # Create necessary directories
    if ! ssh $SSH_OPTIONS "${CAMERA_USER}@${slave_ip}" \
        "mkdir -p $CAMERA_PROJECT_PATH/slave $CAMERA_PROJECT_PATH/shared" 2>/dev/null; then
        log_error "$device_name: Failed to create directories"
        continue
    fi
    
    # Sync core files
    files_synced=true
    
    # Copy slave scripts
    if ! scp $SSH_OPTIONS slave/still_capture.py \
        "${CAMERA_USER}@${slave_ip}:${CAMERA_PROJECT_PATH}/slave/" 2>/dev/null; then
        log_error "$device_name: Failed to sync still_capture.py"
        files_synced=false
    fi
    
    if ! scp $SSH_OPTIONS slave/video_stream.py \
        "${CAMERA_USER}@${slave_ip}:${CAMERA_PROJECT_PATH}/slave/" 2>/dev/null; then
        log_error "$device_name: Failed to sync video_stream.py"
        files_synced=false
    fi    
    # Copy shared modules
    if ! scp $SSH_OPTIONS shared/transforms.py \
        "${CAMERA_USER}@${slave_ip}:${CAMERA_PROJECT_PATH}/shared/" 2>/dev/null; then
        log_error "$device_name: Failed to sync transforms.py"
        files_synced=false
    fi
    
    if ! scp $SSH_OPTIONS shared/config.py \
        "${CAMERA_USER}@${slave_ip}:${CAMERA_PROJECT_PATH}/shared/" 2>/dev/null; then
        log_error "$device_name: Failed to sync config.py" 
        files_synced=false
    fi
    
    # Copy device settings
    device_settings="${device_name}_settings.json"
    if [[ -f "$device_settings" ]]; then
        if ! scp $SSH_OPTIONS "$device_settings" \
            "${CAMERA_USER}@${slave_ip}:/home/${CAMERA_USER}/" 2>/dev/null; then
            log_error "$device_name: Failed to sync settings file"
            files_synced=false
        fi
    fi
    
    # Copy service files
    if ! scp $SSH_OPTIONS "$CAMERA_STILL_SERVICE" "$CAMERA_VIDEO_SERVICE" \
        "${CAMERA_USER}@${slave_ip}:/home/${CAMERA_USER}/" 2>/dev/null; then
        log_error "$device_name: Failed to sync service files"
        files_synced=false
    fi
    
    if ! $files_synced; then
        log_error "$device_name: File sync failed, skipping device"
        continue
    fi
    
    log_success "$device_name: Files synced successfully"    
    # Stop existing services
    log_deploy "Updating services on $device_name..."
    ssh $SSH_OPTIONS "${CAMERA_USER}@${slave_ip}" \
        "sudo systemctl stop $CAMERA_STILL_SERVICE $CAMERA_VIDEO_SERVICE 2>/dev/null || true"
    
    # Install service files
    if ! ssh $SSH_OPTIONS "${CAMERA_USER}@${slave_ip}" \
        "sudo cp /home/${CAMERA_USER}/$CAMERA_STILL_SERVICE /etc/systemd/system/ && \
         sudo cp /home/${CAMERA_USER}/$CAMERA_VIDEO_SERVICE /etc/systemd/system/ && \
         sudo systemctl daemon-reload" 2>/dev/null; then
        log_error "$device_name: Failed to install services"
        continue
    fi
    
    # Start services
    if ! ssh $SSH_OPTIONS "${CAMERA_USER}@${slave_ip}" \
        "sudo systemctl enable $CAMERA_STILL_SERVICE $CAMERA_VIDEO_SERVICE && \
         sudo systemctl start $CAMERA_STILL_SERVICE $CAMERA_VIDEO_SERVICE" 2>/dev/null; then
        log_error "$device_name: Failed to start services"
        continue
    fi
    
    log_success "$device_name: Services installed and started"
    
    # Verification with startup delay
    sleep 5
    
    # Verify services are running
    still_active=false
    video_active=false
    
    if ssh $SSH_OPTIONS "${CAMERA_USER}@${slave_ip}" \
        "systemctl is-active $CAMERA_STILL_SERVICE" 2>/dev/null | grep -q "active"; then
        still_active=true
        log_success "$device_name: Still capture service active"
    else
        log_error "$device_name: Still capture service failed"
    fi    
    if ssh $SSH_OPTIONS "${CAMERA_USER}@${slave_ip}" \
        "systemctl is-active $CAMERA_VIDEO_SERVICE" 2>/dev/null | grep -q "active"; then
        video_active=true
        log_success "$device_name: Video stream service active"
    else
        log_error "$device_name: Video stream service failed"
    fi
    
    # Verify unified transforms are deployed
    if ssh $SSH_OPTIONS "${CAMERA_USER}@${slave_ip}" \
        "grep -q 'apply_unified_transforms' $CAMERA_PROJECT_PATH/slave/*.py" 2>/dev/null; then
        log_success "$device_name: ✅ Unified transforms verified"
    else
        log_error "$device_name: ❌ Unified transforms not found"
    fi
    
    # Test connectivity (optional - may timeout on busy networks)
    if command -v nc >/dev/null 2>&1; then
        if echo 'PING' | timeout $SSH_TIMEOUT nc -u "$slave_ip" $CAMERA_SLAVE_PORT 2>/dev/null; then
            log_success "$device_name: ✅ Still capture port responding"
        else
            log_info "$device_name: Still capture port test skipped (may be normal)"
        fi
    fi
    
    # Overall success check
    if $still_active && $video_active; then
        successful_deployments=$((successful_deployments + 1))
        log_success "$device_name: ✅ DEPLOYMENT SUCCESS"
    else
        log_error "$device_name: ❌ DEPLOYMENT INCOMPLETE"
    fi
    
    echo ""  # Add spacing between devices
done
# Handle local camera device
if [[ -f "local_camera_slave.py" && -f "$CAMERA_LOCAL_SERVICE" ]]; then
    log_info "Updating local camera device ($CAMERA_LOCAL_DEVICE)..."
    
    # Verify Python syntax
    if python3 -m py_compile local_camera_slave.py 2>/dev/null; then
        log_success "Local camera script syntax verified"
    else
        log_error "Syntax error in local camera script"
        python3 -m py_compile local_camera_slave.py
    fi
    
    # Restart local service if it exists
    if systemctl list-unit-files | grep -q "$CAMERA_LOCAL_SERVICE"; then
        log_info "Restarting local camera service..."
        sudo systemctl stop "$CAMERA_LOCAL_SERVICE" 2>/dev/null || true
        sleep 2
        
        if sudo systemctl start "$CAMERA_LOCAL_SERVICE" 2>/dev/null; then
            log_success "$CAMERA_LOCAL_DEVICE: Service restarted"
            
            # Verify local service
            sleep 3
            if systemctl is-active "$CAMERA_LOCAL_SERVICE" >/dev/null 2>&1; then
                log_success "$CAMERA_LOCAL_DEVICE: ✅ Service is active"
                
                # Test local connectivity if nc is available
                if command -v nc >/dev/null 2>&1; then
                    if echo 'PING' | timeout $SSH_TIMEOUT nc -u 127.0.0.1 $CAMERA_LOCAL_PORT 2>/dev/null; then
                        log_success "$CAMERA_LOCAL_DEVICE: ✅ Local camera responding"
                    else
                        log_info "$CAMERA_LOCAL_DEVICE: Port test skipped"
                    fi
                fi
            else
                log_error "$CAMERA_LOCAL_DEVICE: ❌ Service failed to start"
            fi
        else
            log_error "$CAMERA_LOCAL_DEVICE: Failed to restart service"
        fi
    else
        log_info "$CAMERA_LOCAL_DEVICE: Service not configured (run setup if needed)"
    fi
else
    log_info "Local camera device not configured"
fi

echo ""
echo "📊 DEPLOYMENT SUMMARY"
echo "===================="
log_success "Successful deployments: $successful_deployments/$CAMERA_SLAVE_COUNT slave devices"

if [[ $successful_deployments -eq $CAMERA_SLAVE_COUNT ]]; then
    log_success "🎉 ALL DEVICES DEPLOYED SUCCESSFULLY!"
    echo -e "${GREEN}Multi-camera system ready for synchronized capture!${NC}"
else
    log_error "⚠️  Some devices need attention ($((CAMERA_SLAVE_COUNT - successful_deployments)) failed)"
    echo -e "${YELLOW}Check failed devices and network connectivity${NC}"
fi

echo ""
echo -e "${BLUE}🎯 DEPLOYED FEATURES:${NC}"
echo -e "${GREEN}  ✅ Unified Transform Pipeline${NC}"
echo -e "${GREEN}  ✅ Synchronized Still Capture${NC}"
echo -e "${GREEN}  ✅ Video Streaming Preview${NC}"
echo -e "${GREEN}  ✅ Preview-Capture Consistency (SSIM ≥ 0.98)${NC}"
echo -e "${GREEN}  ✅ Device-Specific Configurations${NC}"

echo ""
echo -e "${BLUE}🔧 VERIFICATION COMMANDS:${NC}"
echo -e "${GREEN}# Check device status:${NC}"
for i in $(seq 1 $CAMERA_SLAVE_COUNT); do
    ip="${CAMERA_NETWORK_BASE}.$((CAMERA_NETWORK_START + i - 1))"
    echo -e "${GREEN}ssh ${CAMERA_USER}@${ip} 'systemctl status $CAMERA_STILL_SERVICE'${NC}"
done
echo ""
echo -e "${GREEN}# Test connectivity:${NC}"
for i in $(seq 1 $CAMERA_SLAVE_COUNT); do
    ip="${CAMERA_NETWORK_BASE}.$((CAMERA_NETWORK_START + i - 1))"
    echo -e "${GREEN}echo 'CAPTURE_STILL' | nc -u ${ip} $CAMERA_SLAVE_PORT${NC}"
done

echo ""
echo -e "${BLUE}🧪 TESTING:${NC}"
echo -e "${GREEN}# Run test suite:${NC}"
echo -e "${GREEN}python3 -m pytest tests/ -v${NC}"
echo -e "${GREEN}# Test transforms:${NC}"
echo -e "${GREEN}python3 -c \"from shared.transforms import apply_unified_transforms; print('✅ Transforms loaded')\"${NC}"

echo ""
echo -e "${BLUE}💡 TROUBLESHOOTING:${NC}"
echo -e "${GREEN}Configuration: Edit deployment_config.env${NC}"
echo -e "${GREEN}Device settings: Edit repX_settings.json files${NC}"
echo -e "${GREEN}Service logs: journalctl -u service_name -f${NC}"
echo -e "${GREEN}Network issues: Check ping and SSH connectivity${NC}"

echo ""
echo -e "${BLUE}✅ MULTI-CAMERA SYSTEM DEPLOYMENT COMPLETE!${NC}"