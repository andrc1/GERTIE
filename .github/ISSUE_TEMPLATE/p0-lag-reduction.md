---
name: P0 - System Lag Reduction
about: Reduce 5-10 second lag to under 2 seconds
title: '[P0] Performance: 5-10 second lag on operations'
labels: 'P0-blocker, performance, bug'
assignees: ''
---

## Problem Description

User testing identified 5-10 second lag as the biggest usability issue:
- Slow response to button clicks
- Delayed preview updates
- Capture operation takes too long
- Settings changes lag

## Current State

**Reported lag**: 5-10 seconds for most operations  
**Target**: <2 seconds for all operations  
**Ideal**: <1 second (may be unrealistic with 8 cameras)

## Root Causes to Investigate

### Network Congestion
- 8 concurrent video streams (640×360 @ 10 FPS each)
- UDP packets may be overwhelming network
- No rate limiting or flow control

### GUI Thread Blocking
- Operations running on main thread
- Blocking GUI during network calls
- No async processing

### Inefficient Encoding
- JPEG encoding for every frame
- No frame skipping or adaptive quality
- Redundant encoding operations

### Multiple Network Requests
- Separate request per camera for same operation
- No request batching
- Sequential instead of parallel operations

## Investigation Steps

1. **Profile network usage**:
   ```bash
   # On control1
   iftop -i eth0
   # During GUI operation, note bandwidth usage
   ```

2. **Profile CPU usage**:
   ```bash
   # On each Pi
   top -b -n 1 | head -20
   ```

3. **Measure operation timing**:
   ```python
   # Add timing to critical operations
   import time
   start = time.time()
   # ... operation ...
   print(f"Operation took {time.time() - start:.2f}s")
   ```

4. **Test with reduced preview FPS**:
   - Try 5 FPS instead of 10 FPS
   - Test with single camera vs all 8
   - Measure improvement

## Proposed Optimizations

### Quick Wins (1-2 days)
- [ ] Reduce preview FPS from 10 to 5-8 FPS
- [ ] Lower preview bitrate/quality
- [ ] Add frame skipping during operations
- [ ] Use threading for network operations

### Medium Term (2-3 days)
- [ ] Implement request batching (one command → all cameras)
- [ ] Add async frame processing
- [ ] Optimize JPEG encoding (lower quality, faster algorithm)
- [ ] Profile and fix hotspots

### Long Term (3-4 days)
- [ ] Adaptive frame rate (slow during operations, normal idle)
- [ ] Connection pooling for TCP requests
- [ ] Implement caching where appropriate
- [ ] UDP packet prioritization

## Acceptance Criteria

- [ ] Button clicks respond in <1 second
- [ ] Capture completes in <3 seconds (all 8 cameras)
- [ ] Settings changes apply in <2 seconds
- [ ] Preview remains responsive during operations
- [ ] No timeout errors in updatelog.txt
- [ ] User perceives system as "fast enough"

## Testing Protocol

1. Deploy optimization
2. Use stopwatch to measure operations:
   - Click "Capture All" → Images saved
   - Change brightness slider → Preview updates
   - Click "Restart Streams" → Streams active
   - Open/close settings dialog

3. Log all timings to updatelog.txt

4. Compare before/after measurements

## Trade-offs

- Lower FPS = Less smooth preview (acceptable for focus checking)
- Lower quality = Less accurate preview (not acceptable if impacts WYSIWYG)
- Async operations = More complex code (acceptable if tested)

## Dependencies

- None (can be done in parallel with other P0 fixes)
- May reveal network or hardware bottlenecks

## Estimated Effort

3-4 days (iterative optimization)

## Related Files

- `master/camera_gui/core/gui_base.py`
- `master/camera_gui/core/network_manager.py`
- `slave/video_stream.py`
- `shared/config.py` (FPS settings)
