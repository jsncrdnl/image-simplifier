@REM winget install Python.Python.3.8
py -m pip install --upgrade pip
py -m pip install pyinstaller pillow opencv-python
pyinstaller --onefile process_image.py
move /y .\dist\process_image.exe .