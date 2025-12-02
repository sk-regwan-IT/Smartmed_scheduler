Software Environment and Setup
==============================

Development Software (versions)
- Python: 3.9+ (tested on macOS darwin 24.6.0)
- Streamlit: >= 1.38.0
- pandas: >= 2.0.0
- bcrypt: >= 4.0.1
- altair: >= 5.0.0
- openai: >= 1.11.0 (optional for analysis)
- python-dateutil: >= 2.8.2

Testing Software
- Python unittest (bundled with Python 3.9+)

Setup Instructions
1) Create virtual environment and install dependencies:
   - `python3 -m venv .venv`
   - `source .venv/bin/activate`
   - `pip install -U pip`
   - `pip install -r requirements.txt`

2) (Optional) Enable AI analysis:
   - Set environment variable `OPENAI_API_KEY="sk-..."` or add it to `.streamlit/secrets.toml`.

3) (Optional) Choose data directory (CSV storage):
   - `export SMARTMED_DATA_DIR="/path/to/data"`
   - Defaults to `<repo>/data`.

4) Run the application:
   - `streamlit run app.py`

5) Run automated tests:
   - `python -m unittest discover -s tests -p "test_*.py"`

Notes
- Tests isolate storage by setting `SMARTMED_DATA_DIR` to a temporary directory per test case.
- The AI module tests run in fallback mode by unsetting `OPENAI_API_KEY` to avoid external dependencies.


