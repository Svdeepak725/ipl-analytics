# IPL Dot Ball Analyzer

Small Streamlit app to visualize dot-ball statistics and generate AI insights.

Prerequisites

- Python 3.10+ (project uses a virtual environment at `venv`)
- (Optional) an OpenAI API key for AI insights

Setup

1. Create and activate a virtual environment (if you don't have the `venv` folder):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

2. Install dependencies:

```powershell
pip install -r requirements.txt
```

3. Add your OpenAI API key to `.env` (optional, for AI insights):

```
OPENAI_API_KEY=sk-...
```

Run the app

```powershell
# from the project root
C:/Users/ADMIN/Desktop/deepak/ipl\ dot\ balls/venv/Scripts/python.exe -m streamlit run app.py
```

Notes

- The app uses the checked-in dataset at `data/ipl_ball_by_ball.csv` by default and can fall back to KaggleHub if you set `DATA_SOURCE=kaggle`.
- If you want the app accessible on your LAN, run without `--server.headless` or configure the server options in Streamlit.
