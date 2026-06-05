# Care Transition Efficiency & Placement Outcome Analytics

Streamlit dashboard + analytics for evaluating UAC care pipeline transition efficiency and placement outcomes.

## Run (Windows)
### 1) Setup
```bat
cd C:/Users/badal/Desktop/care_transition_analytics
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### 2) Start dashboard
Either:
```bat
streamlit run app.py --server.port 8502 --server.headless=true --browser.serverAddress=127.0.0.1
```

Or use the provided script:
```bat
scripts\run_streamlit.bat
```

Open:
- http://localhost:8502

## Dataset
Server-side default dataset:
- `data/fixed_dataset.csv`

You can also upload a different CSV in the sidebar.

## Project structure
- `app.py` - Streamlit entrypoint
- `src/` - analytics logic + plotting helpers
- `data/` - dataset(s)
- `requirements.txt` - Python dependencies
- `scripts/` - helper run scripts

