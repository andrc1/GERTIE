# Changelog

All notable changes to the GERTIE camera system.

## [Unreleased] - Development Branch

### Added (2025-10-06)
- Deployment automation via `sync_to_slaves.sh`
  - Syncs code to all 8 cameras (7 remote + 1 local)
  - Restarts services automatically
  - Comprehensive logging to updatelog.txt
  - Network and service health checks
  
- Testing automation via `run_gui_with_logging.sh`
  - Captures GUI output (stdout, stderr, exceptions)
  - Logs service errors from all cameras
  - System state before/after testing
  - All output to single log file

- Complete deployment workflow documentation
  - DEPLOYMENT_WORKFLOW.md - Step-by-step deployment guide
  - READY_FOR_DEPLOYMENT.md - Pre-deployment checklist
  - GRDP_v5.md - Troubleshooting prompt for Claude + DC

### Fixed (2025-10-06)
- **WYSIWYG Fix #1**: Changed preview aspect ratio from 4:3 to 16:9
  - Preview resolution: 640x480 → 640x360
  - Now matches sensor capture aspect ratio (4608x2592)
  - Eliminates field-of-view mismatch between preview and capture
  - Critical for scientific imaging accuracy

### Changed (2025-10-06)
- Deployment method: Direct git → USB transfer workflow
  - Better suits users without GitHub experience
  - Centralized logging on control1
  - Consistent updatelog.txt format

## [1.0.0] - GOLDEN_REFERENCE (User Testing)

### Working Features
- 8-camera synchronized capture system
- Real-time video preview on all cameras
- Individual camera settings (brightness, contrast, saturation)
- Image transforms (flip, crop, rotation, grayscale)
- GUI control interface
- Network communication (UDP video, TCP still capture)
- Service-based deployment (systemd)

### Known Issues (From User Testing)
- Preview aspect ratio doesn't match capture (4:3 vs 16:9)
- Crop coordinates don't scale correctly
- 5-10 second system lag on operations
- Occasional camera capture failures (inconsistent, undocumented)
- Camera settings don't always sync between preview and capture
- Dome height insufficient for forceps (hardware issue)
- Platform height causes back pain (hardware issue)

---

## Priority Fix Roadmap

### P0 - Production Blockers (3-5 weeks)
1. ✅ WYSIWYG aspect ratio (IN TESTING)
2. ⏳ Time synchronization on GUI launch
3. ⏳ Telemetry logging system
4. ⏳ System lag reduction
5. ⏳ Camera capture reliability
6. ⏳ Hardware modifications

### P1 - High Priority (4-5 weeks)
- Camera calibration system
- Full manual camera controls (shutter, ISO, WB, sharpness)
- Interactive crop with visual feedback
- Status indicators and progress tracking
- Keyboard shortcuts
- Audio feedback

### P2 - Medium Priority (5-6 weeks)
- Resolution switching
- Settings profiles
- Gallery enhancements
- Documentation and testing

### P3 - Future Enhancements
- Advanced image processing
- Workflow automation
- Remote access capabilities

---

## Development Notes

### Versioning
- **main branch**: GOLDEN_REFERENCE (stable, tested)
- **development branch**: Active development
- **fix/* branches**: Specific bug fixes

### Testing Process
1. Develop fixes on MacBook
2. Deploy via USB to control1
3. Test with run_gui_with_logging.sh
4. Analyze updatelog.txt
5. Iterate based on results

### Git Workflow
- Frequent commits with descriptive messages
- Tag successful deployments
- Merge to main only after successful hardware testing
