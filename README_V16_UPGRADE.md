# Frappe v16 Upgrade Guide

## Overview

This document outlines the changes made to upgrade the Fiber Management app from Frappe v14 to v16.

## Key Changes Made

### 1. File Structure Updates

- **Added `pyproject.toml`**: New standard Python packaging file for v16 compatibility
- **Updated `__manifest__.py`**: Simplified structure with v16 compatible format
- **Enhanced `hooks.py`**: Added v16 specific configuration settings

### 2. Version Requirements Updated

- **Python**: 3.8+ (was 3.7+)
- **Node.js**: 18.x+ (was 14.x+)
- **Frappe Framework**: v16+ (was v14)
- **ERPNext**: v16+ (optional dependency)

### 3. Configuration Changes

#### `pyproject.toml` Features
- Modern Python packaging with setuptools
- Development dependencies configuration
- Code formatting tools (black, flake8)
- Testing framework (pytest)
- Package discovery and data inclusion

#### `hooks.py` Updates
```python
# New v16 specific settings
app_version = "1.0.0"
frappe_version = "16.0.0"
enable_api_v2 = True
enable_realtime_events = True
enable_background_jobs = True
doc_events_old_format = False
legacy_permissions = False
```

#### `__manifest__.py` Simplification
- Removed extensive v16-specific configuration
- Maintained core app metadata
- Clean dependency structure

### 4. Dependencies

#### Core Requirements (`requirements.txt`)
- `frappe>=16.0.0`
- `erpnext>=16.0.0`
- Updated supporting libraries for v16 compatibility

#### Development Tools
- `black>=23.0.0` for code formatting
- `flake8>=6.0.0` for linting
- `pytest>=7.4.0` for testing

### 5. Installation Guide Updates

Updated `INSTALLATION.md` with:
- Node.js 18.x installation instructions
- Python 3.8+ requirement
- Frappe v16 branch specification
- Updated system requirements

## Migration Steps

### For New Installations

1. Use the updated installation guide in `INSTALLATION.md`
2. Follow the standard Frappe v16 bench setup process
3. Install the app using the new structure

### For Existing Installations

1. **Backup your data**
   ```bash
   bench --site your-site.local backup --with-files
   ```

2. **Update Frappe Framework**
   ```bash
   bench switch-to-branch version-16 frappe
   bench switch-to-branch version-16 erpnext  # if using ERPNext
   ```

3. **Update app files**
   - Replace old configuration files with new versions
   - Update dependencies in `requirements.txt`

4. **Run migrations**
   ```bash
   bench --site your-site.local migrate
   bench build
   bench restart
   ```

5. **Verify installation**
   - Check app functionality
   - Verify all DocTypes work correctly
   - Test API endpoints

## Compatibility Notes

### Breaking Changes
- **API v2**: New API endpoints available, old endpoints deprecated
- **Real-time Events**: Enhanced real-time capabilities
- **Background Jobs**: Improved job processing system
- **Type Annotations**: Full Python type annotation support

### Deprecated Features
- Legacy permission system disabled
- Old document event format not supported
- Deprecated Frappe v14 APIs removed

### New Features Enabled
- API v2 for enhanced REST API capabilities
- Real-time event system for live updates
- Improved background job processing
- Enhanced type checking and IDE support

## Testing

After upgrade, verify:

1. **App Installation**
   ```bash
   bench --site your-site.local list-apps
   ```

2. **DocType Functionality**
   - Create test projects
   - Verify fiber route creation
   - Test equipment management

3. **API Endpoints**
   - Test mapping API
   - Verify field API functionality
   - Check forms API operations

4. **Web Interfaces**
   - Dashboard accessibility
   - Mobile compatibility
   - Form responsiveness

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Check `requirements.txt` dependencies
   - Verify Python version compatibility

2. **API Failures**
   - Ensure API v2 is enabled in hooks
   - Check permission configurations

3. **Build Issues**
   - Clear cache: `bench clear-cache`
   - Rebuild assets: `bench build --force`

4. **Database Issues**
   - Run migrations: `bench --site your-site.local migrate`
   - Check database compatibility

### Support

For additional help:
- Check Frappe v16 documentation
- Review upgrade logs
- Test in development environment first

## Conclusion

The Fiber Management app is now fully compatible with Frappe v16, offering:
- Enhanced performance
- Modern Python packaging
- Improved API capabilities
- Better development experience
- Enhanced security features

All core functionality remains intact while taking advantage of v16's new features and improvements.
