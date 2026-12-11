# Minimax Tic-Tac-Toe

Play against a Minimax opponent or explore each move with Coach Hints. Search metrics show the work behind the AI's last turn.

## Demo

![Application demo](assets/demo.gif)

## Key Features

- Optimal Minimax opponent with alpha-beta pruning
- Human-first and AI-first play
- Win, Draw, and Loss coach hints
- Search state counts and elapsed time

## How It Works

The board is a nine-cell list. Minimax scores terminal positions and alpha-beta pruning removes branches that cannot improve the decision. Coach hints run the same search from each available human move.

## Quickstart

From this project folder, install the workspace dependencies and start the app.

```powershell
pip install -r ../requirements.txt
streamlit run app.py
```

The prepared workspace environment can also run the project directly.

```powershell
..\venv\Scripts\python.exe -m streamlit run app.py
```

For a separate checkout of this folder, create a virtual environment and use `pip install -r requirements.txt`.

## Verification

Run `python verify_ai.py` from this folder.
