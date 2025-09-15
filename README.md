# Multi-Camera Synchronized Capture System

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Tests](https://img.shields.io/badge/tests-101%20passing-green.svg)](tests/)

A professional multi-camera system for synchronized still image capture and real-time video streaming across multiple Raspberry Pi devices. Features unified image transforms, comprehensive testing, and automated deployment.

## ✨ Features

- **🎯 Synchronized Capture**: Capture high-resolution images across multiple cameras simultaneously
- **📹 Live Preview**: Real-time video streaming with transform preview
- **🔄 Unified Transforms**: Single source of truth for image transforms (flip, crop, rotation, brightness)
- **⚡ Preview-Capture Consistency**: Guaranteed SSIM ≥ 0.98 between preview and captured images
- **🎛️ GUI Control**: Intuitive master GUI for controlling all camera devices
- **🧪 Comprehensive Testing**: 101 tests covering all functionality and edge cases
- **🚀 Automated Deployment**: One-command deployment to all slave devices
- **⚙️ Configurable**: Environment-based configuration for different network setups

## 🏗️ Architecture

```
┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│   Master GUI    │◄─────►│   Camera Rep1   │       │   Camera Rep2   │
│  (Control Hub)  │       │  192.168.1.101  │       │  192.168.1.102  │
└─────────────────┘       └─────────────────┘       └─────────────────┘
         │                          │                          │
         ▼                          ▼                          ▼
┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│   Camera Rep8   │       │   Camera Rep3   │  ...  │   Camera Rep7   │
│ (Local/Master)  │       │  192.168.1.103  │       │  192.168.1.107  │
└─────────────────┘       └─────────────────┘       └─────────────────┘
```

### Components

- **Master Node**: GUI control interface and local camera (rep8)
- **Slave Nodes**: Remote camera devices (rep1-rep7)  
- **Unified Transforms**: Shared image processing pipeline
- **Network Communication**: UDP-based command and streaming protocol

## 📁 Project Structure

```
camera_system_integrated_final/
├── master/                     # Master GUI and control logic
│   ├── __main__.py            # GUI application entry point
│   └── camera_gui/            # GUI components
├── slave/                      # Slave device capture/streaming
│   ├── still_capture.py       # High-resolution image capture
│   ├── video_stream.py        # Real-time video streaming
│   └── __main__.py            # Slave service entry point
├── shared/                     # Shared utilities and transforms
│   ├── transforms.py          # Unified image transform pipeline
│   └── config.py              # Configuration management
├── tests/                      # Comprehensive test suite
│   ├── unit/                  # Unit tests for all components
│   └── integration/           # Integration and consistency tests
├── scripts/                    # Utility scripts
├── config_files/              # Configuration templates
├── sync_to_slaves_github.sh   # Automated deployment script
├── deployment_config.env.example  # Configuration template
├── requirements.txt           # Python dependencies
└── *.service                  # Systemd service definitions
```

## 🚀 Quick Start

### Prerequisites

- Raspberry Pi devices with cameras (tested on Pi 4)
- Python 3.8+ on all devices
- Network connectivity between master and slaves
- SSH access to slave devices

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/camera-system.git
   cd camera-system
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure deployment**
   ```bash
   cp deployment_config.env.example deployment_config.env
   # Edit deployment_config.env with your network settings
   ```

4. **Deploy to slave devices**
   ```bash
   ./sync_to_slaves_github.sh
   ```

### Configuration

Edit `deployment_config.env` with your network setup:

```bash
# User Configuration
CAMERA_USER="pi"                    # SSH username
CAMERA_PROJECT_PATH="/home/pi/camera_system_integrated_final"

# Network Configuration  
CAMERA_NETWORK_BASE="192.168.1"    # Base IP
CAMERA_NETWORK_START=101            # Starting IP (192.168.1.101)
CAMERA_SLAVE_COUNT=7                # Number of slaves

# Device Configuration
CAMERA_LOCAL_DEVICE="rep8"          # Local device name
CAMERA_SLAVE_PREFIX="rep"           # Device prefix
```

### Device Settings

Customize individual camera settings in `repX_settings.json` files:

```json
{
  "brightness": -10,
  "contrast": 50,
  "flip_vertical": false,
  "rotation": 0,
  "resolution": "4608x2592",
  "crop_enabled": false,
  "jpeg_quality": 95
}
```

## 🎮 Usage

### Start the Master GUI

```bash
cd master
python3 -m camera_gui
```

### Manual Slave Control

Start services on slave devices:
```bash
sudo systemctl start still_capture.service
sudo systemctl start video_stream.service
```

### Capture Images

Through GUI or command line:
```bash
echo 'CAPTURE_STILL' | nc -u 192.168.1.101 6000
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
# All tests (101 tests)
python3 -m pytest tests/ -v

# Unit tests only
python3 -m pytest tests/unit/ -v

# Integration tests
python3 -m pytest tests/integration/ -v

# With coverage report
python3 -m pytest tests/ -v --cov=shared --cov=slave --cov=master
```

### Test Categories

- **Transform Tests**: Verify image processing consistency
- **Preview-Capture Tests**: Ensure SSIM ≥ 0.98 between preview and capture
- **Device Tests**: Test device-specific configurations
- **Integration Tests**: End-to-end functionality verification
- **Performance Tests**: Memory and processing benchmarks

## 🔧 Development

### Setting Up Development Environment

1. **Install development dependencies**
   ```bash
   pip install -r requirements.txt
   pip install pytest pytest-cov
   ```

2. **Run pre-commit checks**
   ```bash
   python3 -m pytest tests/unit/ -v
   python3 -m py_compile **/*.py
   ```

### Adding New Features

1. Write tests first in `tests/unit/` or `tests/integration/`
2. Implement functionality in appropriate module
3. Update configuration templates if needed
4. Run full test suite to ensure no regressions
5. Update documentation

## 📖 API Reference

### Transform Pipeline

```python
from shared.transforms import apply_unified_transforms

# Apply transforms to image for preview
transformed_frame = apply_unified_transforms(frame, device_name)

# Apply transforms for still capture  
final_image = apply_unified_transforms_for_still(image, device_name)
```

### Configuration Management

```python
from shared.config import load_device_settings

# Load device-specific settings
settings = load_device_settings("rep1")
brightness = settings.get("brightness", 0)
```

## 🔍 Troubleshooting

### Common Issues

**Services not starting**
```bash
# Check service status
sudo systemctl status still_capture.service
sudo journalctl -u still_capture.service -f

# Restart services
sudo systemctl restart still_capture.service video_stream.service
```

**Network connectivity issues**
```bash
# Test device reachability
ping 192.168.1.101

# Test port connectivity
echo 'PING' | nc -u 192.168.1.101 6000
```

**Transform inconsistencies**
```bash
# Verify unified transforms deployed
ssh pi@192.168.1.101 'grep -n apply_unified_transforms /home/pi/camera_system_integrated_final/slave/*.py'

# Run transform tests
python3 -m pytest tests/unit/test_transforms.py -v
```

### Configuration Issues

**Deployment failures**
- Check `deployment_config.env` settings
- Verify SSH key authentication
- Ensure target directories exist
- Check network connectivity

**Camera not detected**
- Verify camera ribbon connection
- Check camera enabled in `raspi-config`
- Test with `raspistill -t 1000`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Write tests for new functionality
4. Implement the feature
5. Ensure all tests pass (`python3 -m pytest tests/ -v`)
6. Commit changes (`git commit -m 'Add amazing feature'`)
7. Push to branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

### Contribution Guidelines

- Maintain test coverage above 90%
- Follow existing code style and patterns
- Update documentation for new features
- Ensure backward compatibility
- Add appropriate error handling

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Built for synchronized multi-camera photography applications
- Optimized for Raspberry Pi hardware and PiCamera
- Inspired by professional camera control systems

## 📞 Support

For questions, issues, or contributions:

- 📋 [Issues](https://github.com/yourusername/camera-system/issues)
- 💬 [Discussions](https://github.com/yourusername/camera-system/discussions)
- 📧 Email: your-email@example.com

---

**Status**: Production Ready 🚀 | **Tests**: 101 Passing ✅ | **Coverage**: 90%+ 📊