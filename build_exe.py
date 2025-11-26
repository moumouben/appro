#!/usr/bin/env python
import os
import sys
import subprocess

# Fix console encoding for Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

os.chdir(r'c:\Users\INFORMATICIEN_ETUS\Desktop\appro')

cmd = [
    sys.executable, 
    '-m', 
    'PyInstaller',
    '--onefile',
    '--windowed',
    '--name=etusat_approvisionnement',
    'main.py'
]

print("Building EXE...")
print(f"Command: {' '.join(cmd)}")
result = subprocess.run(cmd, capture_output=True, text=True)

print("STDOUT:")
print(result.stdout)
print("\nSTDERR:")
print(result.stderr)
print(f"\nReturn code: {result.returncode}")

if result.returncode == 0:
    exe_path = r'c:\Users\INFORMATICIEN_ETUS\Desktop\appro\dist\etusat_approvisionnement.exe'
    if os.path.exists(exe_path):
        print(f"\n✓ EXE created successfully: {exe_path}")
    else:
        print("\n✗ EXE not found after build")
else:
    print("\n✗ Build failed")
