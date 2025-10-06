---
name: P0 - Camera Capture Reliability
about: Fix random capture failures across cameras
title: '[P0] Reliability: Random camera capture failures'
labels: 'P0-blocker, reliability, bug'
assignees: ''
---

## Problem Description

User testing reported "some cameras not capturing images despite restarts" - inconsistent failures that are:
- Undocumented (no pattern identified)
- Unknown cause
- Not personally experienced by developer
- Potentially affecting any camera (rep1-8)

## Impact

**CRITICAL**: Random failures make system unreliable for scientific work. Zero-failure capture is required.

## Investigation Needed

Since failures are undocumented and inconsistent, first gather data:

### Data Collection (via updatelog.txt)

Monitor for patterns over multiple test sessions:
- Which cameras fail most often?
- What operations precede failures?
- Are errors logged by services?
- Network issues correlated?
- Memory/temperature spikes?

### Potential Root Causes

1. **Network timeouts**:
   - TCP still capture on port 6000 may timeout
   - No retry logic implemented
   - Connection pooling issues

2. **Service crashes**:
   - Python exceptions killing services
   - Memory leaks over time
   - File descriptor exhaustion

3. **Camera hardware issues**:
   - Overheating
   - Power supply problems
   - Cable/connection issues

4. **Race conditions**:
   - Concurrent captures conflicting
   - Settings changes during capture
   - File system contention

5. **Memory exhaustion**:
   - High-res images consuming RAM
   - No cleanup between captures
   - Memory leaks in services

## Implementation Plan

### Phase 1: Detection (1-2 days)

Add comprehensive error detection:

```python
# In still_capture.py
try:
    image = picam2.capture_array()
    if image is None:
        log_error("capture_array returned None")
    if image.size == 0:
        log_error("captured empty image")
except Exception as e:
    log_error(f"capture failed: {e}")
    log_error(traceback.format_exc())
```

### Phase 2: Recovery (1-2 days)

Implement automatic recovery:

- **Watchdog monitoring**: Detect service crashes
- **Auto-restart**: Restart failed services
- **Retry logic**: Retry failed captures (3 attempts)
- **Circuit breaker**: Temporary disable failing cameras
- **Health checks**: Periodic camera test captures

### Phase 3: Prevention (1-2 days)

Fix underlying causes:

- **Memory management**: Clean up after each capture
- **Connection pooling**: Reuse TCP connections
- **Timeout handling**: Reasonable timeouts + retries
- **Error recovery**: Graceful degradation
- **Resource monitoring**: Log memory/CPU before failures

## Watchdog Implementation

```python
# Pseudocode for watchdog
def watchdog_monitor():
    while True:
        for camera in cameras:
            if not camera.heartbeat_received(timeout=30):
                log_warning(f"{camera} no heartbeat")
                restart_camera_service(camera)
        time.sleep(10)
```

## Acceptance Criteria

- [ ] Zero capture failures in 4+ hour test session
- [ ] 1000+ consecutive successful captures
- [ ] Failed captures automatically retry
- [ ] Service crashes auto-recover within 10 seconds
- [ ] All failures logged with detailed diagnostics
- [ ] Graceful degradation (continue with working cameras)

## Testing Protocol

### Stress Test
```bash
# Capture 1000 images, one every 5 seconds
for i in {1..1000}; do
    echo "Capture $i at $(date)"
    # Trigger capture
    sleep 5
done

# Check for failures
grep -i "fail\|error" /home/andrc1/Desktop/updatelog.txt
```

### Long-Running Test
```bash
# Run GUI for 4+ hours
# Capture periodically
# Monitor updatelog.txt for any failures
```

### Fault Injection
```bash
# Kill services randomly to test recovery
while true; do
    sleep $((RANDOM % 300 + 60))  # 1-5 minutes
    VICTIM="rep$((RANDOM % 7 + 1))"
    ssh andrc1@192.168.0.20$VICTIM "sudo systemctl stop video_stream.service"
    echo "Killed $VICTIM, testing recovery..."
done
```

## Success Metrics

Track in telemetry logs:
- Capture success rate (target: 99.9%+)
- Mean time between failures (target: >100 captures)
- Recovery time from failure (target: <10 seconds)
- Service uptime (target: >99.9%)

## Dependencies

- Telemetry logging (P0) - needed to track failures
- Time synchronization (P0) - for accurate failure timestamps

## Estimated Effort

3-4 days (detection + recovery + prevention)

## Related Files

- `slave/still_capture.py` (main capture logic)
- `slave/video_stream.py` (heartbeat)
- `master/camera_gui/core/network_manager.py` (retry logic)
- New: `shared/watchdog.py` (health monitoring)

## Notes

This is a high-priority fix but requires real-world testing data to diagnose. The first deployment should focus on comprehensive logging to capture failure patterns.
