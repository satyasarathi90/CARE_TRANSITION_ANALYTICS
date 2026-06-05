@echo off
setlocal

cd /d %~dp0\.. 

if not exist .venv\Scripts\activate (
  echo Virtual environment not found: .venv
  echo Create it first: python -m venv .venv
  echo Then run: .venv\Scripts\activate
  exit /b 1
)

call .venv\Scripts\activate

REM Run dashboard
streamlit run app.py --server.port 8502 --server.headless=true --browser.serverAddress=127.0.0.1

