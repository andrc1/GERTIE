# GERTIE System Testing and Diagnostics Guide

## Overview
This guide covers the comprehensive testing and diagnostic tools available in the GERTIE camera system for troubleshooting and validation.

## Testing Tools Overview

### 1. Camera Diagnostics (`camera_diagnostics.py`)
**Purpose**: Comprehensive system testing and problem identification
**When to use**: Initial setup, troubleshooting, system validation

**Features:**
- Network interface validation
- Port binding verification
- Slave connectivity testing
- Heartbeat monitoring
- Video streaming validation
- Still image capture testing
- Detailed reporting and logging

### 2. Simple Video Test (`simple_video_test.py`)
**Purpose**: Focused video streaming validation without GUI complexity
**When to use**: Video streaming issues, performance testing, debugging

**Features:**
- Lightweight video reception testing
- Real-time statistics display
- Heartbeat monitoring
- Command sending (start/stop streams)
- Performance metrics (FPS, data rates)

### 3. Configuration Test (`config_test.py`)
**Purpose**: Network and configuration validation
**When to use**: Setup verification, network troubleshooting

## Diagnostic Workflow

### Step 1: Initial System Check
```bash
# Run comprehensive diagnostics first
python3 camera_diagnostics.py
```

This will perform:
1. ✅ Network interface validation
2. ✅ Port binding tests
3. ✅ Slave connectivity checks
4. ✅ Heartbeat reception monitoring
5. ✅ Video streaming validation
6. ✅ Still image capture testing

### Step 2: Focused Video Testing
If video issues are identified:
```bash
# Run focused video test
python3 simple_video_test.py
```

This provides:
- Real-time video statistics
- FPS and data rate monitoring
- Simplified troubleshooting
- Clear pass/fail results

### Step 3: Configuration Validation
```bash
# Test network configuration
python3 config_test.py
```

## Test Results Interpretation

### Comprehensive Diagnostics Results

#### ✅ All Tests Pass
- System is fully operational
- If GUI still shows issues, problem is in display code
- Check GUI video processing and ImageTk integration

#### ❌ Network Interface Test Fails
**Problem**: Master IP not configured correctly
**Solutions:**
- Update MASTER_IP in `shared/config.py`
- Configure network interface: `sudo ip addr add 192.168.0.200/24 dev eth0`
- Check network configuration: `hostname -I`

#### ❌ Port Binding Test Fails
**Problem**: Required ports are in use by other processes
**Solutions:**
- Check port usage: `sudo netstat -tulpn | grep :5001`
- Stop conflicting services
- Change port numbers in configuration
- Restart networking: `sudo systemctl restart networking`

#### ❌ Slave Connectivity Test Fails
**Problem**: Cannot reach slave devices
**Solutions:**
- Verify slave devices are powered on
- Check network connectivity: `ping 192.168.0.201`
- Verify IP addresses in configuration
- Check network switch/router connectivity
- Ensure all devices on same subnet

#### ❌ Heartbeat Reception Test Fails
**Problem**: Slave services not running or not sending heartbeats
**Solutions:**
- Start slave services: `sudo systemctl start camera_slave`
- Check slave service status: `sudo systemctl status camera_slave`
- View slave logs: `journalctl -u camera_slave -f`
- Check firewall: `sudo ufw status`

#### ❌ Video Reception Test Fails
**Problem**: Video streaming not working
**Solutions:**
- Check camera permissions on slaves
- Verify picamera2 installation: `python3 -c "import picamera2"`
- Test camera directly: `libcamera-hello --list-cameras`
- Check slave video logs
- Verify network bandwidth

#### ❌ Still Image Test Fails
**Problem**: Image capture not working
**Solutions:**
- Test camera capture: `libcamera-still -o test.jpg`
- Check storage space: `df -h`
- Verify camera permissions
- Check still capture logs

### Simple Video Test Results

#### ✅ Video Streaming Working
- Video packets received from slaves
- FPS and data rates displayed
- Issue likely in GUI display code

#### ❌ No Video Data Received
- Check slave camera permissions
- Verify picamera2 installation
- Test camera hardware
- Check network connectivity

## Logging and Monitoring

### Log Locations
- **Comprehensive Diagnostics**: `camera_diagnostics.log`
- **System Logs**: `journalctl -u camera_master` / `journalctl -u camera_slave`
- **Application Logs**: Check individual component logs

### Real-time Monitoring
```bash
# Watch master service logs
journalctl -u camera_master -f

# Watch slave service logs (on slave devices)
journalctl -u camera_slave -f

# Monitor network traffic
sudo tcpdump -i eth0 port 5002
```

## Performance Testing

### Network Performance
```bash
# Test network bandwidth between master and slave
iperf3 -s  # On master
iperf3 -c 192.168.0.200  # On slave
```

### Camera Performance
```bash
# Test camera capture speed
time libcamera-still -o test.jpg

# Test video encoding performance
libcamera-vid -t 10000 -o test.h264
```

## Advanced Troubleshooting

### GUI-Specific Issues
If diagnostics pass but GUI shows no video:
1. Check PIL/ImageTk imports in GUI code
2. Verify tkinter threading model
3. Test image processing pipeline
4. Check video decoding/display functions

### Network Issues
```bash
# Check routing table
route -n

# Test specific ports
telnet 192.168.0.201 5001

# Monitor packet loss
ping -c 100 192.168.0.201 | grep loss
```

### Camera Hardware Issues
```bash
# List camera devices
libcamera-hello --list-cameras

# Test camera with different settings
libcamera-still --width 1920 --height 1080 -o test.jpg

# Check camera module connection
dmesg | grep -i camera
```

## Service Management

### Systemd Service Operations
```bash
# Start services
sudo systemctl start camera_master
sudo systemctl start camera_slave

# Enable auto-start
sudo systemctl enable camera_master
sudo systemctl enable camera_slave

# Check status
sudo systemctl status camera_master

# Restart services
sudo systemctl restart camera_slave

# View logs
journalctl -u camera_master --since "1 hour ago"
```

### Manual Service Testing
```bash
# Test master manually
cd camera_system_integrated_final/master
python3 -m master

# Test slave manually
cd camera_system_integrated_final/slave
python3 -m slave
```

## Automated Testing Scripts

### Daily Health Check
Create a script for regular system validation:
```bash
#!/bin/bash
# health_check.sh
python3 /path/to/simple_video_test.py
if [ $? -eq 0 ]; then
    echo "$(date): System healthy" >> /var/log/camera_health.log
else
    echo "$(date): System issues detected" >> /var/log/camera_health.log
    # Send alert or notification
fi
```

### Continuous Monitoring
Set up cron job for regular testing:
```bash
# Edit crontab
crontab -e

# Add entry for hourly checks
0 * * * * /home/pi/health_check.sh
```

## Best Practices

### Testing Schedule
1. **Initial Setup**: Run comprehensive diagnostics
2. **Daily**: Simple video test
3. **Weekly**: Full diagnostic suite
4. **After Changes**: All tests before deployment

### Documentation
- Log all test results
- Document configuration changes
- Track performance metrics over time
- Maintain troubleshooting history

### Maintenance
- Regular service restarts
- Log file rotation
- Network connectivity verification
- Hardware health monitoring

This testing framework ensures reliable operation and quick problem resolution in the GERTIE camera system.
