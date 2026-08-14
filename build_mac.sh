#!/bin/bash
echo "Installing dependencies..."
pip install -r requirements.txt
pip install pyinstaller

echo "Building macOS Executable..."
pyinstaller --clean --onefile --noconsole --add-data "static:static" --name "TejasMasalaERP_mac" --exclude-module torch --exclude-module torchaudio --exclude-module torchvision --exclude-module scipy --exclude-module matplotlib --exclude-module sympy --exclude-module PIL --exclude-module tkinter --exclude-module PySide6 --exclude-module shiboken6 --exclude-module ipython --exclude-module jedi --exclude-module PyQt5 --exclude-module PyQt6 --exclude-module pytest --exclude-module playwright --hidden-import uvicorn.logging --hidden-import uvicorn.loops --hidden-import uvicorn.loops.auto --hidden-import uvicorn.protocols --hidden-import uvicorn.protocols.http --hidden-import uvicorn.protocols.http.auto --hidden-import uvicorn.protocols.websockets --hidden-import uvicorn.protocols.websockets.auto --hidden-import uvicorn.lifespan --hidden-import uvicorn.lifespan.on main.py

echo "Build complete! The file is located in dist/TejasMasalaERP_mac"
