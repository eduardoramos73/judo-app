@echo off
echo Gerando icone...
python gerar_icone.py

echo.
echo Compilando executavel...
python -m PyInstaller --onefile --windowed ^
  --collect-all PyQt5 ^
  --name="JudoApp" ^
  --icon=icon.ico ^
  --add-data "icon.png;." ^
  main.py

echo.
echo Build concluido! Executavel em dist\JudoApp.exe
pause
