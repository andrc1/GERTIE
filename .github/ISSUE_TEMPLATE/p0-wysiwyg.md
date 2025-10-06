---
name: P0 - WYSIWYG Aspect Ratio Synchronization
about: Preview and capture must have matching 16:9 aspect ratios
title: '[P0] WYSIWYG: Preview aspect ratio doesn't match capture'
labels: 'P0-blocker, WYSIWYG, bug'
assignees: ''
---

## Problem Description

Preview shows 4:3 aspect ratio (640×480) while capture is 16:9 (4608×2592), causing field-of-view mismatch. Preview shows a cropped view of what will actually be captured.

## Impact

**CRITICAL**: System is scientifically invalid without WYSIWYG. Users cannot reliably frame specimens.

## Root Cause

- Preview: `slave/video_stream.py` line 149 - `'resolution': '640x480'`
- Capture: `slave/still_capture.py` line 82 - `'resolution': '4608x2592'`

## Fix Status

- [x] Fix #1: Change preview to 640×360 (16:9) - **IN TESTING**
- [ ] Fix #2: Coordinate scaling for crop feature
- [ ] Fix #3: Verify all camera controls sync
- [ ] Fix #4: Test interactive crop boundaries

## Testing

### Expected Behavior
- Preview displays in 16:9 aspect ratio (wider view)
- Field of view matches captured images exactly
- Crop rectangle shows exact capture boundaries

### Testing Steps
1. Deploy via sync_to_slaves.sh
2. Launch GUI with run_gui_with_logging.sh
3. Capture image from any camera
4. Compare preview to captured file
5. Verify field of view matches

## Log Analysis

After testing, attach `/home/andrc1/Desktop/updatelog.txt` showing:
- Deployment success/failure
- Service status for all 8 cameras
- GUI launch and capture operations
- Any errors or warnings

## Dependencies

- Must be fixed before P1 camera controls
- Blocks interactive crop feature
- Required for all scientific imaging

## Related Files

- `slave/video_stream.py`
- `slave/still_capture.py`
- `shared/transforms.py`

## Branch

`development` → `fix/wysiwyg-aspect-ratio`
