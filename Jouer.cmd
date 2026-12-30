@echo off
setlocal
cd /d "%~dp0"
set "ENVJEU=%LOCALAPPDATA%\OutbreakCity\venv"
if not exist "%ENVJEU%\Scripts\python.exe" (
    python -m venv "%ENVJEU%"
    if errorlevel 1 goto erreur
)
set "PYJEU=%ENVJEU%\Scripts\python.exe"
"%PYJEU%" -c "from importlib.metadata import version; assert 'streamlit=='+version('streamlit') == open('requirements.txt').read().strip()" 2>nul
if errorlevel 1 (
    "%PYJEU%" -m pip install -r requirements.txt
    if errorlevel 1 goto erreur
)
"%PYJEU%" -c "import urllib.request; assert urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health',timeout=2).read().strip()==b'ok'" 2>nul
if not errorlevel 1 (
    start "" "http://127.0.0.1:8501"
    exit /b 0
)
echo Pour arreter le jeu, appuie sur Ctrl+C dans cette fenetre.
"%PYJEU%" -m streamlit run app.py --server.address=127.0.0.1 --server.port=8501 --browser.serverAddress=127.0.0.1 --server.headless=false --browser.gatherUsageStats=false
if not errorlevel 1 exit /b 0
:erreur
echo Le jeu ne peut pas demarrer. Verifie Python et les instructions du fichier README.md.
pause
exit /b 1
