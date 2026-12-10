# PageTurner Books | Customer Assistant

A customer support assistant for bookstore questions. Ordered rules answer questions about hours, returns, shipping, tracking, and books.

## Demo

![Application demo](assets/demo.gif)

## Key Features

- Typo-tolerant keyword matching
- Topic-aware follow-up answers
- Quick question chips
- Optional rule and context inspector

## How It Works

The assistant normalizes each message, repairs nearby domain keywords with difflib, then evaluates ordered word and phrase rules. A per-session topic provides follow-up context.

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

Run `python test_chatbot.py` from this folder.
