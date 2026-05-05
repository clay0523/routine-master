# 💪 Routine Master

> Stop repeating yourself. Every session, freshly built.

Routine Master is a Streamlit web app that randomly generates structured workout routines so you never have to think "what am I doing today?" again. Pick your options, hit Generate, and get a complete plan — instantly.

---

## Features

- **1-Day or 1-Week plans** — Single session or a full 7-day split
- **Full or Half workouts** — 10–12 exercises or a focused 6-exercise session
- **Push / Pull / Leg & Core / Random** — Classic training splits
- **Weekly pattern selection** — Two pre-built weekly templates
- **Equipment filter** — All, Bodyweight, Dumbbell, Barbell, Machine, or Cable
- **Difficulty filter** — All, Beginner, Intermediate, or Advanced
- **Workout summary** — Total exercises, sets, reps, and equipment needed
- **AI Form Coach** — Select any exercise and expand its form tip into full coaching cues (main cue, common mistake, beginner advice)
- **Regenerate** — Instantly shuffle a new random routine with the same settings

---

## Project Structure

```
routine-master/
│
├── app.py               # Main Streamlit application
├── requirements.txt     # Python dependencies
├── README.md            # This file
└── data/
    └── exercises.csv    # Exercise database (90+ exercises)
```

---

## How to Install

1. **Clone or download** this repository to your computer.

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate        # macOS / Linux
   venv\Scripts\activate           # Windows
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run Locally

```bash
streamlit run app.py
```

The app will open automatically in your browser at `http://localhost:8501`.

---

## Exercise Database

The file `data/exercises.csv` contains 90+ exercises with these columns:

| Column | Description |
|---|---|
| `name` | Exercise name |
| `class` | Push, Pull, or Leg and Core |
| `muscle_group` | Specific muscle targeted |
| `equipment` | Equipment required |
| `difficulty` | Beginner / Intermediate / Advanced |
| `form_tip` | Short coaching cue |

You can add your own exercises to the CSV by following the same format.

---

## How the AI Form Coach Works

The Form Coach is a **rule-based coaching agent** — no external API needed.

1. Each exercise in the database has a `form_tip` (the reliable source of truth).
2. When you click **Explain Form Tip**, the agent enhances the tip with:
   - **Main Cue** — The original form tip from the database.
   - **Common Mistake** — A muscle-group-specific mistake to watch for.
   - **Coaching Advice** — Difficulty-appropriate guidance (Beginner / Intermediate / Advanced).

The agent enhances the tip; it never replaces the database data.

---

## Workout Size Reference

| Size | Exercises | Sets | Reps | ~Total Reps |
|---|---|---|---|---|
| Full | 10–12 | 4 | 12 | ~480 |
| Half | 6 | 4 | 10 | ~240 |

---

## Deployment on Streamlit Cloud

This app is ready to deploy on [Streamlit Cloud](https://streamlit.io/cloud):

1. Push the project to a **public GitHub repository**.
2. Go to [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **New app**, select your repo, and set the main file to `app.py`.
4. Click **Deploy** — done!

No secrets or environment variables are required for the base version.

---

## Future Improvements

- AI-powered form tips via Claude or OpenAI API
- Workout history and progress tracking
- Export routine to PDF
- Custom exercise addition via the UI
- Rest timer integration
- Dark / Light theme toggle

---

*Built with Python · Streamlit · Pandas*
