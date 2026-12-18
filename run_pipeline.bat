@echo off
cd /d "C:\Users\Bismillah Traders\Documents\cakedaddy-pipeline-lab"
call .venv\Scripts\activate.bat
echo ===== %date% %time% ===== >> logs\pipeline.log
python src\simulate_new_orders.py >> logs\pipeline.log 2>&1
python src\run_pipeline.py >> logs\pipeline.log 2>&1