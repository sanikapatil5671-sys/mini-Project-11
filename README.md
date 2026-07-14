# Object Color Tracker - Direct app.py Fixed

This ZIP is fixed for the `app.py not found` error.
The ZIP root contains `app.py` directly.

## Easy Run
Double-click:

`START_APP.bat`

## VS Code Run
Open the extracted folder in VS Code, then run:

```powershell
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python app.py
```

Open browser:

`http://127.0.0.1:5000`

## Features
- Python single file app
- OpenCV color object tracking
- NumPy HSV mask processing
- Flask web deployment
- HTML/CSS/JavaScript included inside app.py
- SQLite database logging
- CSV export
- Pandas optional CSV export support
- Matplotlib optional chart support
- OpenCV fallback chart if Matplotlib has error
- Tkinter GUI launcher: `python app.py --gui`

## Error Fix
If you see:

`can't open file ... app.py: [Errno 2] No such file or directory`

then your terminal is in the wrong folder. Run:

```powershell
dir
```

`app.py` must appear in the output.
