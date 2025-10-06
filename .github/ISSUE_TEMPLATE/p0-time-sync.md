---
name: P0 - Time Synchronization
about: Synchronize clocks across all cameras on GUI launch
title: '[P0] Time sync: Cameras have different clock times'
labels: 'P0-blocker, system, enhancement'
assignees: ''
---

## Problem Description

Cameras (rep1-8) may have different system times, causing:
- Inconsistent timestamps in logs
- File naming conflicts
- Invalid telemetry data
- Metadata accuracy issues

## Impact

**CRITICAL**: Scientific data requires accurate, synchronized timestamps for reproducibility.

## Proposed Solution

Implement automatic time sync from control1 to all slaves on GUI launch:

```bash
# On GUI startup, for each slave:
ssh andrc1@192.168.0.201 "sudo date -s '$(date)'"
```

## Implementation Requirements

1. Time sync runs before GUI enables capture
2. Validate sync success (compare times)
3. Re-sync on connection recovery
4. Log sync status for all cameras
5. Show sync indicator in GUI status bar

## Acceptance Criteria

- [ ] All 8 cameras within 1 second of control1 time
- [ ] Sync completes in <10 seconds
- [ ] Failed sync prevents capture with warning
- [ ] Sync status visible in GUI
- [ ] Logged to updatelog.txt

## Testing

1. Check camera times before sync:
   ```bash
   for ip in 201 202 203 204 205 206 207; do
       ssh andrc1@192.168.0.$ip "date"
   done
   ```

2. Launch GUI (should auto-sync)

3. Verify times match:
   ```bash
   date && for ip in 201 202 203 204 205 206 207; do
       ssh andrc1@192.168.0.$ip "date"
   done
   ```

## Dependencies

- Required before telemetry system
- Blocks accurate logging
- Needed for file naming consistency

## Estimated Effort

1 day

## Related Files

- `master/camera_gui/main.py` (add startup sync)
- `master/camera_gui/core/network_manager.py` (sync function)
- `sync_to_slaves.sh` (could include sync)
