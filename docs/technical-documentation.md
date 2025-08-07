# GERTIE Camera System Technical Documentation

## System Overview
GERTIE is a distributed camera control system designed for multi-camera surveillance and monitoring applications. The system consists of a central master device that controls multiple slave Raspberry Pi devices, each equipped with camera modules.

## Architecture Deep Dive

### Communication Protocol
The system uses a hybrid UDP/TCP approach:
- **UDP**: Real-time video streaming and control commands (low latency)
- **TCP**: High-quality still image transfer (reliable delivery)
- **Heartbeat**: Regular status updates from slaves to master

### Master Device Responsibilities
1. **GUI Management**: Tkinter-based interface for user interaction
2. **Network Coordination**: Manages communication with all slave devices
3. **Image Storage**: Receives and stores captured images with timestamps
4. **Status Monitoring**: Tracks slave device health and connectivity
5. **Command Dispatch**: Sends control commands to selected or all slaves

### Slave Device Responsibilities
1. **Camera Control**: Direct interface with Pi Camera modules
2. **Video Encoding**: Real-time H.264 encoding for streaming
3. **Command Processing**: Responds to master commands immediately
4. **Status Reporting**: Sends heartbeat and status information
5. **Image Capture**: High-resolution still image capture and transmission

## Network Configuration Details

### IP Address Scheme
```
Master:  192.168.0.200
Slave 1: 192.168.0.201 (rep1)
Slave 2: 192.168.0.202 (rep2)
Slave 3: 192.168.0.203 (rep3)
Slave 4: 192.168.0.204 (rep4)
Slave 5: 192.168.0.205 (rep5)
Slave 6: 192.168.0.206 (rep6)
Slave 7: 192.168.0.207 (rep7)
```

### Port Assignments
- **5001**: Control commands (UDP)
- **5002**: Video streaming (UDP)
- **5003**: Heartbeat monitoring (UDP)
- **6000**: Still image transfer (TCP)

## Software Components

### Master GUI (`master/gui.py`)
The main GUI application provides:
- Real-time video display grid (2x3 layout)
- Individual camera controls for each slave
- Bulk operations (all cameras)
- Captured image gallery viewer
- Device status indicators
- Audio feedback for user actions

Key features:
- Threaded video reception to prevent GUI freezing
- Automatic slave discovery via heartbeat monitoring
- Error handling and connection recovery
- Image timestamp and slave identification
- Configurable grid layout

### Slave Services
#### Video Streaming (`slave/video_stream.py`)
- Uses picamera2 library for camera access
- H.264 encoding for efficient streaming
- Configurable resolution and frame rate
- Automatic stream start/stop based on commands

#### Still Capture (`slave/still_capture.py`)
- High-resolution JPEG capture
- TCP server for reliable image transmission
- Timestamp and device identification
- Error handling for camera access issues

#### Command Handler (`slave/command_handler.py`)
- UDP command listener
- Command parsing and dispatch
- Support for multiple command types:
  - START_STREAM
  - STOP_STREAM
  - CAPTURE_STILL
  - SHUTDOWN
  - REBOOT
  - PING_TEST

### Shared Configuration (`shared/config.py`)
Centralized configuration management:
- Network addresses and ports
- Device mappings
- GUI layout settings
- Directory paths

## Installation and Deployment

### System Requirements
- Raspberry Pi 3B+ or newer (Pi 4 recommended for master)
- Raspberry Pi OS Lite or Desktop
- Pi Camera Module v2 or compatible
- Network connectivity (Ethernet preferred)
- Python 3.9+

### Required Python Packages
```bash
# Core packages
python3-picamera2
python3-opencv
python3-tk
libcamera-apps

# Additional dependencies
python3-numpy
python3-PIL
pygame  # For audio feedback
```

### Installation Scripts
#### Master Installation (`install.sh`)
- Installs required packages
- Sets up directory structure
- Configures systemd service
- Creates launcher scripts

#### Slave Installation (`install_slave.sh`)
- Installs camera and streaming packages
- Enables camera interface
- Configures slave service
- Sets up auto-start capabilities

### Systemd Services
#### Master Service (`camera_master.service`)
```ini
[Unit]
Description=Camera Master GUI
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/camera_system_integrated_final/master
ExecStart=/usr/bin/python3 -m master
Restart=always

[Install]
WantedBy=multi-user.target
```

#### Slave Service (`camera_slave.service`)
```ini
[Unit]
Description=Camera Slave Service
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/camera_system_integrated_final/slave
ExecStart=/usr/bin/python3 -m slave
Restart=always

[Install]
WantedBy=multi-user.target
```

## Diagnostic and Troubleshooting Tools

### Camera Diagnostics (`camera_diagnostics.py`)
Comprehensive system testing tool that performs:

1. **Network Interface Test**: Verifies master IP configuration
2. **Port Binding Test**: Ensures all required ports are available
3. **Slave Connectivity Test**: Tests network connectivity to all slaves
4. **Heartbeat Reception Test**: Monitors slave status reporting
5. **Video Reception Test**: Validates video streaming functionality
6. **Still Image Test**: Tests high-resolution image capture

### Configuration Test (`config_test.py`)
Network and configuration validation utility.

### Utility Scripts
- `startup_script.sh`: Automated system startup
- `restart_all_slaves.sh`: Batch slave management
- `gui2.py`: Alternative GUI implementation

## Performance Considerations

### Video Streaming Optimization
- H.264 hardware encoding on Pi 4
- Configurable resolution and bitrate
- UDP packet size optimization
- Buffer management for smooth playback

### Network Performance
- Ethernet preferred over WiFi for stability
- VLAN isolation for camera traffic
- QoS configuration for real-time streams
- Bandwidth monitoring and management

### System Resources
- Memory usage optimization for multiple streams
- CPU load balancing across cores
- Storage management for captured images
- Temperature monitoring for sustained operation

## Security Considerations

### Network Security
- Isolated network segment recommended
- Firewall configuration for required ports only
- SSH key-based authentication
- Regular security updates

### Access Control
- User authentication for GUI access
- Command authorization
- Audit logging for all operations
- Secure storage of captured images

## Maintenance and Monitoring

### Log Management
- Centralized logging for all components
- Automatic log rotation
- Error alerting and notification
- Performance metrics collection

### Health Monitoring
- Heartbeat monitoring for all devices
- Network connectivity checks
- Camera hardware status
- System resource monitoring

### Backup and Recovery
- Configuration backup procedures
- Image archive management
- System restore capabilities
- Disaster recovery planning

## Future Enhancements

### Planned Features
- Web-based GUI interface
- Mobile application support
- Cloud storage integration
- Motion detection and alerts
- Video recording capabilities
- Advanced camera controls (zoom, focus)

### Scalability Improvements
- Dynamic slave discovery
- Load balancing for large deployments
- Hierarchical master-slave architecture
- Database integration for metadata

## Troubleshooting Guide

### Common Issues and Solutions

#### No Video Streams
1. Check slave services: `sudo systemctl status camera_slave`
2. Verify network connectivity: `ping 192.168.0.201`
3. Test camera access: `libcamera-hello --list-cameras`
4. Check firewall settings: `sudo ufw status`

#### Missing Heartbeats
1. Verify slave IP addresses in config
2. Check network connectivity
3. Restart slave services
4. Examine log files for errors

#### GUI Freezing
1. Check system resources: `htop`
2. Reduce video resolution
3. Limit concurrent streams
4. Restart master service

#### Image Capture Failures
1. Test camera manually: `libcamera-still -o test.jpg`
2. Check storage space: `df -h`
3. Verify camera permissions
4. Restart camera service

## API Reference

### Command Protocol
Commands sent to slaves via UDP on port 5001:
- `START_STREAM`: Begin video streaming
- `STOP_STREAM`: Stop video streaming
- `CAPTURE_STILL`: Take high-resolution photo
- `SHUTDOWN`: Safe shutdown of slave device
- `REBOOT`: Restart slave device
- `PING_TEST`: Connectivity test

### Response Codes
Heartbeat responses include status information:
- `HEARTBEAT`: Normal operation
- `ERROR`: Error condition
- `STREAMING`: Currently streaming video
- `IDLE`: Ready for commands

This documentation provides a comprehensive overview of the GERTIE camera system for maintenance, troubleshooting, and future development.
