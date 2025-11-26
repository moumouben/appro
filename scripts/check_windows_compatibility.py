import platform
import sys

def check():
    system = platform.system()
    release = platform.release()
    version = platform.version()

    print('System:', system)
    print('Release:', release)
    print('Version:', version)

    if system != 'Windows':
        print('This check is for Windows only.')
        return

    if release in ['7', '8', '8.1']:
        print('Detected legacy Windows (7/8). Recommended: use Python 3.8/3.9 + PyQt5. Run build_legacy.bat to setup.')
    elif release in ['10', '11']:
        print('Detected modern Windows (10/11). You can use default requirements (PyQt6).')
    else:
        print('Unrecognized Windows release. Use modern build (PyQt6) or legacy build (PyQt5) as needed.')

if __name__ == '__main__':
    check()
