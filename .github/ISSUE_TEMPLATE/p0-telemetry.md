---
name: P0 - Telemetry Logging System
about: Comprehensive logging of all capture events and settings
title: '[P0] Telemetry: Need complete capture logging system'
labels: 'P0-blocker, logging, enhancement'
assignees: ''
---

## Problem Description

No systematic logging of capture events, settings applied, or system state. Critical for:
- Debugging capture failures
- Quality assurance for scientific data
- Proving images captured under correct conditions
- Performance monitoring

## Requirements

### What to Log (Per Capture)

**Capture Event**:
- Timestamp (ISO 8601)
- Device ID (rep1-8)
- Capture result (success/failure)
- Filename and file size
- Resolution

**Settings Applied**:
- Brightness, contrast, saturation
- ISO, shutter speed (when implemented)
- White balance mode
- Crop settings (if enabled)
- All transforms (flip, rotate, grayscale)

**System State**:
- Network latency
- Memory usage
- CPU temperature
- Service uptime

**Errors**:
- Exception traces
- Network timeouts
- Service failures
- File system errors

### Log Format

JSON structured logging to file + syslog:

```json
{
  "timestamp": "2025-10-06T14:23:45.123Z",
  "event": "capture",
  "device": "rep1",
  "result": "success",
  "settings": {
    "brightness": 0,
    "contrast": 50,
    "resolution": "4608x2592",
    "crop_enabled": false
  },
  "output": {
    "filename": "rep1_20251006_142345.jpg",
    "size_bytes": 1234567
  },
  "metadata": {
    "capture_duration_ms": 234,
    "network_latency_ms": 12
  }
}
```

### Log Storage

- Primary: `/home/andrc1/camera_logs/captures.log`
- Rotation: Daily at midnight, keep 30 days
- Backup: Copy to master on each capture
- Format: JSON lines (one event per line)

## Implementation

### Files to Modify

1. `slave/still_capture.py`:
   - Add logging before/after capture
   - Log all settings applied
   - Log success/failure with details

2. `master/camera_gui/core/network_manager.py`:
   - Aggregate logs from all cameras
   - Display recent captures in GUI
   - Export log summaries

3. New: `shared/telemetry.py`:
   - Unified logging interface
   - JSON formatting
   - Log rotation

## Acceptance Criteria

- [ ] Every capture attempt logged (success or failure)
- [ ] All camera settings logged with each capture
- [ ] Logs searchable by date, device, or event type
- [ ] Failed captures logged with error details
- [ ] Log viewer in GUI (optional)
- [ ] Logs survive restart/reboot
- [ ] Performance overhead <100ms per capture

## Testing

```bash
# Capture image
# Check log exists
cat /home/andrc1/camera_logs/captures.log | tail -5

# Verify JSON format
cat /home/andrc1/camera_logs/captures.log | tail -1 | python3 -m json.tool

# Check all devices logging
grep -c '"device": "rep[1-8]"' /home/andrc1/camera_logs/captures.log
```

## Dependencies

- Requires time synchronization (P0)
- Needed for debugging capture reliability (P0)
- Foundation for quality metrics (P1)

## Estimated Effort

2-3 days

## Related Files

- `slave/still_capture.py`
- `slave/video_stream.py`
- `master/camera_gui/core/network_manager.py`
- New: `shared/telemetry.py`
