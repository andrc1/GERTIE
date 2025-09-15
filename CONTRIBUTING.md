# Contributing to Multi-Camera System

Thank you for your interest in contributing to the Multi-Camera System! This document provides guidelines and information for contributors.

## 🚀 Getting Started

### Prerequisites

- Python 3.8 or higher
- Git for version control
- Understanding of camera systems and image processing (helpful)
- Raspberry Pi hardware for full testing (optional)

### Development Setup

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/yourusername/camera-system.git
   cd camera-system
   ```

2. **Create a virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install development dependencies**
   ```bash
   pip install -r requirements.txt
   pip install pytest pytest-cov black flake8 isort
   ```

4. **Run the test suite**
   ```bash
   python -m pytest tests/ -v
   ```

## 🧪 Testing Guidelines

### Running Tests

```bash
# Run all tests
python -m pytest tests/ -v

# Run with coverage
python -m pytest tests/ -v --cov=shared --cov=slave --cov=master

# Run specific test categories
python -m pytest tests/unit/ -v           # Unit tests
python -m pytest tests/integration/ -v    # Integration tests
```

### Writing Tests

- **Unit Tests**: Test individual functions and classes in isolation
- **Integration Tests**: Test component interactions and end-to-end workflows
- **Maintain Coverage**: Aim for 90%+ test coverage
- **Test Edge Cases**: Include boundary conditions and error scenarios

Example test structure:
```python
def test_transform_function():
    """Test image transform functionality."""
    # Arrange
    test_image = create_test_image()
    settings = {"brightness": 10, "flip_vertical": True}
    
    # Act
    result = apply_unified_transforms(test_image, "rep1", settings)
    
    # Assert
    assert result is not None
    assert result.shape == test_image.shape
```

## 📝 Code Style

### Formatting Standards

We use automated formatting tools:

- **Black**: Code formatting
- **isort**: Import sorting  
- **flake8**: Linting

Run before committing:
```bash
black shared/ slave/ tests/ scripts/
isort shared/ slave/ tests/ scripts/
flake8 shared/ slave/ tests/ scripts/ --max-line-length=120
```

### Code Guidelines

- Use descriptive variable and function names
- Add docstrings to all public functions and classes
- Keep functions focused and single-purpose
- Handle errors gracefully with appropriate logging
- Follow PEP 8 conventions

Example function documentation:
```python
def apply_unified_transforms(frame, device_name, settings=None):
    """Apply unified image transforms for consistent processing.
    
    Args:
        frame: Input image as numpy array
        device_name: Camera device identifier (e.g., "rep1")
        settings: Optional transform settings dict
        
    Returns:
        Transformed image as numpy array
        
    Raises:
        ValueError: If device_name is invalid
        TransformError: If transform application fails
    """
```

## 🔧 Development Workflow

### Branch Strategy

- **main**: Production-ready code
- **develop**: Integration branch for new features
- **feature/xxx**: Individual feature development
- **bugfix/xxx**: Bug fixes
- **hotfix/xxx**: Critical production fixes

### Contribution Process

1. **Create an issue** describing the bug/feature
2. **Fork the repository** and create a feature branch
3. **Implement changes** with tests
4. **Run the full test suite** and ensure all tests pass
5. **Update documentation** if needed
6. **Submit a pull request** with clear description

### Pull Request Guidelines

- **Clear Title**: Summarize the change in one line
- **Description**: Explain what, why, and how
- **Link Issues**: Reference related issues with "Fixes #123"
- **Small Changes**: Keep PRs focused and reviewable
- **Tests**: Include tests for new functionality
- **Documentation**: Update docs for user-facing changes

Example PR description:
```markdown
## Description
Adds brightness auto-adjustment for camera devices prone to overexposure.

## Changes
- New `auto_brightness()` function in transforms.py
- Device-specific brightness profiles in config
- Tests for brightness adjustment logic
- Updated deployment script to apply profiles

## Testing
- [x] Unit tests pass
- [x] Integration tests pass  
- [x] Manual testing on rep1 and rep4 devices
- [x] Brightness consistency verified

Fixes #42
```

## 🏗️ Architecture Guidelines

### Code Organization

```
├── shared/          # Shared utilities and core logic
├── slave/           # Camera device functionality  
├── master/          # GUI and control logic
├── tests/           # Test suites
├── scripts/         # Utility scripts
└── config_files/    # Configuration templates
```

### Design Principles

- **Single Responsibility**: Each module has one clear purpose
- **Dependency Injection**: Use configuration rather than hardcoded values
- **Error Handling**: Graceful degradation and clear error messages
- **Logging**: Comprehensive logging for debugging
- **Testing**: Test-driven development with high coverage

### Adding New Features

1. **Design**: Consider impact on existing components
2. **Interface**: Define clean APIs and data structures
3. **Implementation**: Follow existing patterns and conventions
4. **Testing**: Unit and integration tests
5. **Documentation**: Update README and code comments
6. **Deployment**: Consider deployment script updates

## 🐛 Bug Reports

### Before Reporting

- Search existing issues to avoid duplicates
- Test with the latest version
- Verify the issue is reproducible
- Gather relevant system information

### Bug Report Template

```markdown
## Bug Description
Brief description of the issue

## Steps to Reproduce
1. Set up camera system with...
2. Run command...
3. Observe error...

## Expected Behavior
What should happen

## Actual Behavior  
What actually happens

## Environment
- OS: Ubuntu 20.04
- Python: 3.9.2
- Hardware: Raspberry Pi 4
- Camera: Pi Camera v2

## Logs
```
Error logs or relevant output
```

## Additional Context
Screenshots, configuration files, etc.
```

## 💡 Feature Requests

### Feature Request Template

```markdown
## Feature Description
Clear description of the proposed feature

## Use Case
Why is this feature needed? What problem does it solve?

## Proposed Solution
How should this feature work?

## Alternatives Considered
Other approaches you've thought about

## Additional Context
Examples, mockups, references, etc.
```

## 🔒 Security

### Reporting Security Issues

**DO NOT** open public issues for security vulnerabilities.

Instead:
- Email security concerns to: security@yourproject.com
- Include detailed steps to reproduce
- Allow reasonable time for fixes before disclosure

### Security Best Practices

- Validate all inputs from network communications
- Use secure defaults in configuration
- Avoid hardcoded credentials or sensitive data
- Sanitize file paths and user inputs
- Use appropriate authentication mechanisms

## 📚 Documentation

### Types of Documentation

- **README**: Getting started and overview
- **Code Comments**: Inline documentation
- **Docstrings**: Function and class documentation  
- **Wiki/Docs**: Detailed guides and tutorials
- **CHANGELOG**: Version history and changes

### Documentation Standards

- Keep documentation up-to-date with code changes
- Use clear, concise language
- Include examples where helpful
- Consider different user skill levels
- Test documentation steps for accuracy

## 🎯 Project Priorities

### Current Focus Areas

1. **Performance Optimization**: Improve capture speed and memory usage
2. **Hardware Compatibility**: Support more camera types and Pi models
3. **Network Resilience**: Better handling of network issues
4. **User Experience**: Improve GUI and error messages
5. **Documentation**: Comprehensive guides and tutorials

### Future Roadmap

- Web-based control interface
- Cloud storage integration
- Advanced image processing features
- Mobile app for remote control
- Professional lighting control integration

## 🤝 Community

### Communication Channels

- **GitHub Issues**: Bug reports and feature requests
- **GitHub Discussions**: General questions and community support
- **Pull Requests**: Code review and collaboration

### Code of Conduct

We're committed to providing a welcoming and inclusive environment:

- Be respectful and constructive
- Focus on what's best for the community
- Show empathy towards other community members
- Accept constructive criticism gracefully
- Help newcomers feel welcome

## 📋 Release Process

### Version Numbering

We follow [Semantic Versioning](https://semver.org/):
- **MAJOR.MINOR.PATCH** (e.g., 2.1.0)
- **MAJOR**: Breaking changes
- **MINOR**: New features (backward compatible)
- **PATCH**: Bug fixes (backward compatible)

### Release Checklist

- [ ] All tests pass
- [ ] Documentation updated
- [ ] Version numbers bumped
- [ ] CHANGELOG updated
- [ ] Release notes prepared
- [ ] Deployment tested

---

## 🙏 Thank You!

Your contributions help make this project better for everyone. Whether you're fixing bugs, adding features, improving documentation, or helping other users, every contribution is valued!

For questions about contributing, feel free to open a GitHub Discussion or reach out to the maintainers.

Happy coding! 🚀