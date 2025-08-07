## Troubleshooting

### Diagnostic Tools
The repository includes comprehensive diagnostic scripts:

#### Comprehensive System Diagnostics
```bash
python3 camera_diagnostics.py
```
This script performs:
- Network interface verification
- Port binding tests
- Slave connectivity checks
- Heartbeat reception monitoring
- Video streaming validation
- Still image capture testing

#### Simple Video Test
```bash
python3 simple_video_test.py
```
Focused video streaming test without GUI complexity:
- Real-time video statistics
- FPS and data rate monitoring
- Lightweight troubleshooting
- Clear pass/fail results

#### Network Configuration Test
```bash
python3 config_test.py
```
Tests network configuration and connectivity.

#### Additional Scripts
- `startup_script.sh`: System startup automation
- `restart_all_slaves.sh`: Batch slave restart utility
- `gui2.py`: Alternative GUI implementation

### Common Issues
1. **No video streams**: Check network connectivity and slave services
2. **Missing heartbeats**: Verify slave IP addresses and firewall settings
3. **Image capture fails**: Ensure camera modules are properly connected
4. **GUI freezing**: Check system resources and video encoding settings

### Detailed Troubleshooting
See [Testing Guide](docs/testing-guide.md) for comprehensive troubleshooting procedures and diagnostic workflows.
