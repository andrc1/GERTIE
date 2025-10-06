# GERTIE Multi-Camera System

**Scientific imaging system for synchronized specimen photography across 8 cameras**

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## Repository Status

**Main Branch**: GOLDEN_REFERENCE (user-tested, stable system)  
**Development Branch**: Active fixes and improvements  
**Deployment**: USB transfer to control1 → sync_to_slaves.sh → 8 cameras

---

## Quick Start

### For Testing (USB Deployment Method)

**Development workflow does NOT require git/GitHub knowledge.**

1. **Download Development Code**:
   - Go to [Development Branch](https://github.com/andrc1/GERTIE/tree/development)
   - Click "Code" → "Download ZIP"
   - Extract to `camera_system_incremental`

2. **Copy to USB Drive**:
   ```bash
   cp -r camera_system_incremental /Volumes/YOUR_USB/
   ```

3. **Deploy on control1** (Raspberry Pi master):
   ```bash
   # Copy from USB
   cp -r /media/usb/camera_system_incremental /home/andrc1/camera_system_integrated_final
   cd /home/andrc1/camera_system_integrated_final
   
   # Make scripts executable
   chmod +x sync_to_slaves.sh run_gui_with_logging.sh
   
   # Deploy to all 8 cameras
   ./sync_to_slaves.sh
   
   # Test with full logging
   ./run_gui_with_logging.sh
   ```

4. **After Testing**:
   ```bash
   # Copy log back to USB
   cp /home/andrc1/Desktop/updatelog.txt /media/usb/
   ```

5. **Report Issues**:
   - Create [GitHub Issue](https://github.com/andrc1/GERTIE/issues) with log file
   - Or email log to developer

---

## System Architecture

### Hardware
- **control1**: Raspberry Pi 5 (master + rep8 local camera)
- **rep1-7**: Raspberry Pi 4 (remote cameras)
- **Cameras**: 8× Arducam IMX519 16MP
- **Network**: 192.168.0.200-207

### Software Stack
- **Master**: Python GUI (Tkinter) on control1
- **Slaves**: Video streaming + still capture services
- **Communication**: UDP (video), TCP (still capture)
- **Logging**: Centralized to `/home/andrc1/Desktop/updatelog.txt`

### Network Ports
| Service | Port | Protocol | Description |
|---------|------|----------|-------------|
| Video Stream | 5002 | UDP | Live preview frames |
| Video Control | 5004 | UDP | Settings, start/stop |
| Still Capture | 6000 | TCP | High-res capture |
| Heartbeat | 5003 | UDP | Health monitoring |

---

## Project Structure

```
camera_system_incremental/
├── master/                          # Control GUI
│   └── camera_gui/
│       ├── main.py                 # GUI entry point
│       ├── core/                   # Core logic
│       ├── widgets/                # UI components
│       └── config/                 # Configuration
│
├── slave/                           # Camera services
│   ├── video_stream.py            # Video preview
│   └── still_capture.py           # Image capture
│
├── shared/                          # Utilities
│   ├── config.py                  # Network config
│   └── transforms.py              # Image transforms
│
├── tests/                           # Test suite
│
├── sync_to_slaves.sh               # Deployment script ⭐
└── run_gui_with_logging.sh         # Testing script ⭐
```

---

## Key Features

### WYSIWYG System (What You See Is What You Get)
Scientific imaging requires exact preview-to-capture matching:
- Preview: 640×360 (16:9 aspect ratio)
- Capture: 4608×2592 (16:9 aspect ratio)
- Same field of view from sensor
- All camera settings synchronized

### Comprehensive Logging
All system activity logs to single file:
- Deployment status (rsync, service restarts)
- GUI output (stdout, stderr, exceptions)
- Service errors from all 8 cameras
- Network and system resources
- Timestamped sections per test session

### Automated Deployment
`sync_to_slaves.sh` handles:
- Code sync to all 8 cameras
- Service restarts with health checks
- Error collection from all devices
- System validation

---

## Current Development

### P0 Fixes (Production Blockers)
Track progress in [Issues](https://github.com/andrc1/GERTIE/issues)

1. WYSIWYG aspect ratio synchronization
2. Time synchronization on GUI launch
3. Telemetry logging system
4. System lag reduction (<2 seconds)
5. Camera capture reliability (zero failures)
6. Hardware: Dome height, platform ergonomics

### Latest Updates (Development Branch)
See [CHANGELOG](CHANGELOG.md) for detailed changes.

---

## Configuration

### Camera Settings (per device)
Each camera has JSON settings file:
```json
{
  "brightness": 0,        # -50 to +50, 0=neutral
  "contrast": 50,         # 0-100, 50=neutral
  "saturation": 50,       # 0-100, 50=neutral
  "iso": 100,            # 100-6400
  "resolution": "640x360", # Preview resolution
  "crop_enabled": false,
  "flip_horizontal": false,
  "flip_vertical": false,
  "grayscale": false,
  "rotation": 0
}
```

### Network Configuration
Edit `shared/config.py`:
```python
MASTER_IP = "192.168.0.200"  # control1
VIDEO_PORT = 5002
CONTROL_PORT = 5004
STILL_PORT = 6000
```

---

## Testing

### Manual Testing
```bash
# On control1
./run_gui_with_logging.sh

# Test checklist:
# - All 8 camera previews display
# - Aspect ratios correct (wider 16:9)
# - Capture images successfully
# - Compare preview to captured images
# - No errors in updatelog.txt
```

### Automated Tests
```bash
cd tests
pytest unit/ integration/
```

---

## Troubleshooting

### Common Issues

**Cameras not displaying**:
```bash
# Check service status
ssh andrc1@192.168.0.201 "systemctl status video_stream.service"

# View logs
ssh andrc1@192.168.0.201 "journalctl -u video_stream.service -n 50"

# Restart service
ssh andrc1@192.168.0.201 "sudo systemctl restart video_stream.service"
```

**Deployment fails**:
```bash
# Check connectivity
for ip in 201 202 203 204 205 206 207; do
    ping -c 1 192.168.0.$ip
done

# View deployment log
tail -100 /home/andrc1/Desktop/updatelog.txt
```

**GUI won't launch**:
```bash
# Check Python dependencies
python3 -c "import picamera2, cv2, tkinter"

# View recent errors
grep ERROR /home/andrc1/Desktop/updatelog.txt | tail -20
```

### Getting Help

1. Check [Issues](https://github.com/andrc1/GERTIE/issues) for similar problems
2. Create new issue with:
   - Description of problem
   - Steps to reproduce
   - Contents of updatelog.txt
   - Screenshots if applicable

---

## Development Workflow

### For Developers Using Git

```bash
# Clone repository
git clone https://github.com/andrc1/GERTIE.git
cd GERTIE

# Switch to development branch
git checkout development

# Make changes
git add .
git commit -m "Fix: description"

# Push to GitHub
git push origin development
```

### For Testers (No Git Required)

1. Download ZIP from development branch
2. Follow USB deployment steps above
3. Test and collect logs
4. Report results via GitHub issues

---

## License

MIT License - See [LICENSE](LICENSE) for details

---

## Support

- **Issues**: [GitHub Issues](https://github.com/andrc1/GERTIE/issues)
- **Documentation**: See `docs/` directory in development branch
- **Email**: [Your contact if you want to add it]

---

## Branches

- **main**: GOLDEN_REFERENCE - Tested, stable system from user testing
- **development**: Active development - Latest fixes and improvements
- **fix/***:  Specific bug fixes and features

---

## Credits

Developed for scientific specimen imaging research.
