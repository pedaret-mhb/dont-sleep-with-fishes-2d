"""
Build script for Don't Sleep With The Fishes 2D
Creates standalone executables for Windows, Linux, and macOS using PyInstaller.
"""
import os
import sys
import subprocess
import shutil
import platform
from pathlib import Path


def get_project_root():
    """Get the project root directory."""
    return Path(__file__).parent.parent


def clean_build_dirs():
    """Clean previous build artifacts."""
    root = get_project_root()
    for dir_name in ['build', 'dist', '__pycache__']:
        path = root / dir_name
        if path.exists():
            shutil.rmtree(path)
            print(f"Cleaned {path}")
    
    # Clean src __pycache__
    src_cache = root / 'src' / '__pycache__'
    if src_cache.exists():
        shutil.rmtree(src_cache)
        print(f"Cleaned {src_cache}")


def build_executable():
    """Build the executable using PyInstaller."""
    root = get_project_root()
    src_dir = root / 'src'
    main_script = src_dir / 'main.py'
    
    # Determine platform
    system = platform.system().lower()
    is_windows = system == 'windows'
    is_linux = system == 'linux'
    is_macos = system == 'darwin'
    
    print(f"Building for {system} ({platform.machine()})")
    
    # PyInstaller options
    pyinstaller_args = [
        'pyinstaller',
        '--noconfirm',
        '--clean',
        '--name', 'DontSleepWithTheFishes',
        '--add-data', f'{src_dir}{os.pathsep}src',
        '--add-data', f'{root / "README.md"}{os.pathsep}.',
        '--hidden-import', 'pygame',
        '--hidden-import', 'pygame.mixer',
        '--hidden-import', 'json',
        '--hidden-import', 'random',
        '--hidden-import', 'math',
        '--hidden-import', 'os',
        '--hidden-import', 'sys',
        '--hidden-import', 'dataclasses',
        '--hidden-import', 'enum',
        '--hidden-import', 'typing',
        '--hidden-import', 'platformdirs',
        '--collect-all', 'pygame',
    ]
    
    # Platform-specific options
    if is_windows:
        pyinstaller_args.extend([
            '--windowed',  # No console window
            '--icon', 'NONE',  # Will use default
        ])
    else:
        pyinstaller_args.extend([
            '--console',  # Keep console for debugging on Linux/macOS
        ])
    
    # Add main script
    pyinstaller_args.append(str(main_script))
    
    print("Running PyInstaller...")
    print(" ".join(pyinstaller_args))
    
    # Run PyInstaller
    env = os.environ.copy()
    env['PYTHONPATH'] = str(src_dir)
    
    result = subprocess.run(pyinstaller_args, cwd=root, env=env, capture_output=True, text=True)
    
    if result.returncode != 0:
        print("BUILD FAILED!")
        print("STDOUT:", result.stdout)
        print("STDERR:", result.stderr)
        return False
    
    print("BUILD SUCCESSFUL!")
    print(result.stdout)
    return True


def create_windows_package():
    """Create Windows distribution package with installer."""
    root = get_project_root()
    dist_dir = root / 'dist' / 'DontSleepWithTheFishes'
    
    if not dist_dir.exists():
        print("Build directory not found!")
        return False
    
    # Create installer batch file
    installer_content = '''@echo off
echo Installing Don't Sleep With The Fishes...
echo.

set "INSTALL_DIR=%LOCALAPPDATA%\\DontSleepWithTheFishes"
set "SHORTCUT_NAME=Don't Sleep With The Fishes.lnk"

if not exist "%INSTALL_DIR%" mkdir "%INSTALL_DIR%"

echo Copying files...
xcopy /E /I /Y "%~dp0*" "%INSTALL_DIR%\\"

echo Creating shortcuts...
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%USERPROFILE%\\Desktop\\%SHORTCUT_NAME%'); $Shortcut.TargetPath = '%INSTALL_DIR%\\DontSleepWithTheFishes.exe'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.Save()"
powershell -Command "$WshShell = New-Object -comObject WScript.Shell; $Shortcut = $WshShell.CreateShortcut('%APPDATA%\\Microsoft\\Windows\\Start Menu\\Programs\\%SHORTCUT_NAME%'); $Shortcut.TargetPath = '%INSTALL_DIR%\\DontSleepWithTheFishes.exe'; $Shortcut.WorkingDirectory = '%INSTALL_DIR%'; $Shortcut.Save()"

echo.
echo Installation complete!
echo You can now play from Desktop or Start Menu.
pause
'''
    
    installer_path = dist_dir / 'install.bat'
    installer_path.write_text(installer_content)
    
    # Create simple launcher
    launcher_content = '''@echo off
cd /d "%~dp0"
start "" "DontSleepWithTheFishes.exe"
'''
    launcher_path = dist_dir / 'play.bat'
    launcher_path.write_text(launcher_content)
    
    # Create README for distribution
    readme_content = '''Don't Sleep With The Fishes 2D - Windows Distribution
========================================================

INSTALLATION:
1. Run install.bat as administrator (creates shortcuts)
   OR
2. Just double-click play.bat to play immediately

UNINSTALL:
- Delete %LOCALAPPDATA%\\DontSleepWithTheFishes folder
- Remove shortcuts from Desktop and Start Menu

SAVE GAMES:
- Stored in %USERPROFILE%\\.dont_sleep_with_fishes\\saves\\
- Survives reinstallation

SYSTEM REQUIREMENTS:
- Windows 10/11 (64-bit)
- 100 MB disk space
- OpenGL 2.1+ compatible graphics

CONTROLS:
- F: Fish
- W: Collect Water
- P: Purify Water
- C: Craft
- I: Inventory
- S: Sleep (at night or when tired)
- ESC: Pause Menu
- F5: Quick Save
- F9: Quick Load

Enjoy surviving the ocean!
'''
    readme_path = dist_dir / 'README.txt'
    readme_path.write_text(readme_content)
    
    # Create portable zip
    zip_name = f'DontSleepWithTheFishes_Portable_{platform.machine()}'
    shutil.make_archive(str(root / 'dist' / zip_name), 'zip', dist_dir)
    print(f"Created portable package: {zip_name}.zip")
    
    return True


def create_linux_package():
    """Create Linux distribution package."""
    root = get_project_root()
    dist_dir = root / 'dist' / 'DontSleepWithTheFishes'
    
    if not dist_dir.exists():
        print("Build directory not found!")
        return False
    
    # Create launch script
    launch_script = '''#!/bin/bash
cd "$(dirname "$0")"
./DontSleepWithTheFishes
'''
    launch_path = dist_dir / 'play.sh'
    launch_path.write_text(launch_script)
    launch_path.chmod(0o755)
    
    # Create desktop entry
    desktop_entry = '''[Desktop Entry]
Name=Don't Sleep With The Fishes
Comment=2D Pixel Survival Game
Exec=%DIR%/play.sh
Icon=%DIR%/icon.png
Terminal=false
Type=Application
Categories=Game;
'''
    desktop_path = dist_dir / 'dont-sleep-with-the-fishes.desktop'
    desktop_path.write_text(desktop_entry.replace('%DIR%', str(dist_dir)))
    
    # Create tar.gz
    tar_name = f'DontSleepWithTheFishes_Linux_{platform.machine()}'
    shutil.make_archive(str(root / 'dist' / tar_name), 'gztar', dist_dir)
    print(f"Created Linux package: {tar_name}.tar.gz")
    
    return True


def create_macos_package():
    """Create macOS app bundle."""
    root = get_project_root()
    dist_dir = root / 'dist' / 'DontSleepWithTheFishes'
    
    if not dist_dir.exists():
        print("Build directory not found!")
        return False
    
    # Create .app bundle structure
    app_dir = root / 'dist' / 'DontSleepWithTheFishes.app'
    contents = app_dir / 'Contents'
    macos = contents / 'MacOS'
    resources = contents / 'Resources'
    
    macos.mkdir(parents=True, exist_ok=True)
    resources.mkdir(parents=True, exist_ok=True)
    
    # Copy executable
    exe_src = dist_dir / 'DontSleepWithTheFishes'
    exe_dst = macos / 'DontSleepWithTheFishes'
    shutil.copy2(exe_src, exe_dst)
    exe_dst.chmod(0o755)
    
    # Copy resources
    for item in dist_dir.iterdir():
        if item.name != 'DontSleepWithTheFishes':
            if item.is_dir():
                shutil.copytree(item, resources / item.name, dirs_exist_ok=True)
            else:
                shutil.copy2(item, resources / item.name)
    
    # Info.plist
    info_plist = '''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleExecutable</key>
    <string>DontSleepWithTheFishes</string>
    <key>CFBundleIdentifier</key>
    <string>com.dontsleepwiththefishes.game</string>
    <key>CFBundleName</key>
    <string>Don't Sleep With The Fishes</string>
    <key>CFBundleVersion</key>
    <string>1.0.0</string>
    <key>CFBundleShortVersionString</key>
    <string>1.0.0</string>
    <key>CFBundlePackageType</key>
    <string>APPL</string>
    <key>LSMinimumSystemVersion</key>
    <string>10.13</string>
    <key>NSHighResolutionCapable</key>
    <true/>
</dict>
</plist>
'''
    (contents / 'Info.plist').write_text(info_plist)
    
    # Create dmg (requires hdiutil on macOS)
    if platform.system() == 'Darwin':
        subprocess.run(['hdiutil', 'create', '-volname', 'DontSleepWithTheFishes', 
                       '-srcfolder', str(app_dir), '-ov', '-format', 'UDZO',
                       str(root / 'dist' / 'DontSleepWithTheFishes.dmg')])
        print("Created macOS DMG")
    
    return True


def main():
    """Main build function."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Build Don't Sleep With The Fishes 2D")
    parser.add_argument('--clean', action='store_true', help='Clean build directories first')
    parser.add_argument('--package', action='store_true', help='Create distribution package after build')
    parser.add_argument('--platform', choices=['windows', 'linux', 'macos', 'all'], 
                       default='auto', help='Target platform')
    
    args = parser.parse_args()
    
    if args.clean:
        clean_build_dirs()
    
    # Build executable
    if not build_executable():
        sys.exit(1)
    
    # Create distribution package
    if args.package:
        system = platform.system().lower()
        
        if args.platform == 'windows' or (args.platform == 'auto' and system == 'windows'):
            create_windows_package()
        elif args.platform == 'linux' or (args.platform == 'auto' and system == 'linux'):
            create_linux_package()
        elif args.platform == 'macos' or (args.platform == 'auto' and system == 'darwin'):
            create_macos_package()
        elif args.platform == 'all':
            create_windows_package()
            create_linux_package()
            create_macos_package()
    
    print("\nBuild complete!")
    print(f"Executable location: {get_project_root() / 'dist' / 'DontSleepWithTheFishes'}")


if __name__ == '__main__':
    main()