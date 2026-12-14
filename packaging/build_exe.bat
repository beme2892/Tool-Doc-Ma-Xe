@echo off
echo ==========================================
echo DANG CAI DAT THU VIEN VA DONG GOI EXE...
echo ==========================================
pip install -r requirements.txt

echo.
echo ==========================================
echo DANG TAO FILE EXE (VUI LONG CHO)...
echo ==========================================
pyinstaller --noconfirm --onefile --windowed --name "DocMaXe" --collect-all easyocr main.py

echo.
echo ==========================================
echo HOAN TAT! File EXE nam trong thu muc "dist".
echo ==========================================
pause