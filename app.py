"""
Routine Master - Business Edition
A trainer management tool for generating, saving, and reviewing client workout routines.

Tabs:
  1. Generate Workout  — select/create client, generate and save routine
  2. Clients           — browse all clients, view history, export previous routines
  3. Trainer Dashboard — business-level metrics across all clients and routines
"""

import streamlit as st
import pandas as pd
import random
import os
import io
from datetime import date

# ──────────────────────────────────────────────
# PAGE CONFIG
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="Routine Master",
    page_icon="💪",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ──────────────────────────────────────────────
# CUSTOM CSS
# ──────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@300;400;600&display=swap');

    .stApp { background: #0f0f0f; color: #f0f0f0; }

    [data-testid="stSidebar"] {
        background: #1a1a1a;
        border-right: 1px solid #2a2a2a;
    }

    h1 {
        font-family: 'Bebas Neue', sans-serif;
        font-size: 3.5rem !important;
        letter-spacing: 4px;
        color: #f5a623 !important;
        line-height: 1.1;
    }
    h2, h3 {
        font-family: 'Bebas Neue', sans-serif;
        letter-spacing: 2px;
        color: #f5a623 !important;
    }

    /* Custom metric card (used in per-day workout summaries) */
    .metric-card {
        background: #1e1e1e;
        border: 1px solid #333;
        border-radius: 8px;
        padding: 16px 20px;
        text-align: center;
    }
    .metric-value {
        font-family: 'Bebas Neue', sans-serif;
        font-size: 2.2rem;
        color: #f5a623;
        line-height: 1;
    }
    .metric-label {
        font-family: 'Inter', sans-serif;
        font-size: 0.75rem;
        color: #888;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 4px;
    }

    /* Day badge shown in weekly view */
    .day-badge {
        background: #f5a623;
        color: #0f0f0f;
        font-family: 'Bebas Neue', sans-serif;
        font-size: 1.2rem;
        letter-spacing: 2px;
        padding: 6px 18px;
        border-radius: 4px;
        display: inline-block;
        margin-bottom: 8px;
    }

    /* Rest day block */
    .rest-day {
        background: #1e1e1e;
        border: 1px dashed #333;
        border-radius: 8px;
        padding: 20px;
        text-align: center;
        color: #555;
        font-family: 'Inter', sans-serif;
        letter-spacing: 1px;
    }

    /* Client profile summary strip */
    .profile-bar {
        background: #1e1e1e;
        border: 1px solid #2a2a2a;
        border-radius: 8px;
        padding: 12px 18px;
        font-family: 'Inter', sans-serif;
        font-size: 0.88rem;
        color: #ccc;
        margin-bottom: 14px;
    }
    .profile-bar span { color: #f5a623; font-weight: 600; }

    /* AI Form Coach box */
    .coach-box {
        background: linear-gradient(135deg, #1a1a1a, #222);
        border: 1px solid #f5a623;
        border-radius: 10px;
        padding: 20px 24px;
        margin-top: 12px;
    }
    .coach-box h4 {
        color: #f5a623;
        font-family: 'Bebas Neue', sans-serif;
        font-size: 1.3rem;
        letter-spacing: 2px;
        margin-bottom: 12px;
    }
    .coach-section { margin-bottom: 10px; }
    .coach-label {
        font-size: 0.7rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        color: #888;
        margin-bottom: 2px;
    }
    .coach-text {
        font-family: 'Inter', sans-serif;
        font-size: 0.95rem;
        color: #e0e0e0;
        line-height: 1.5;
    }

    /* Buttons */
    .stButton > button {
        background: #f5a623 !important;
        color: #0f0f0f !important;
        font-family: 'Bebas Neue', sans-serif !important;
        font-size: 1rem !important;
        letter-spacing: 2px !important;
        border: none !important;
        border-radius: 4px !important;
        padding: 0.5rem 1.5rem !important;
    }
    .stButton > button:hover { background: #e09510 !important; }

    /* Form labels */
    .stSelectbox label, .stRadio label, .stTextInput label,
    .stTextArea label, .stMultiSelect label {
        color: #aaa !important;
        font-family: 'Inter', sans-serif !important;
        font-size: 0.82rem !important;
        text-transform: uppercase !important;
        letter-spacing: 1px !important;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: #1a1a1a;
        border-radius: 8px;
        padding: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        font-family: 'Bebas Neue', sans-serif !important;
        font-size: 1rem !important;
        letter-spacing: 2px !important;
        color: #888 !important;
        background: transparent !important;
        border-radius: 6px !important;
        padding: 8px 20px !important;
    }
    .stTabs [aria-selected="true"] {
        background: #f5a623 !important;
        color: #0f0f0f !important;
    }

    hr { border-color: #2a2a2a !important; }
    .stDataFrame { border-radius: 8px; overflow: hidden; }

    /* Empty state */
    .empty-state {
        text-align: center;
        padding: 60px 0;
        color: #333;
        font-family: 'Inter', sans-serif;
    }
    .empty-state .icon { font-size: 3rem; }
    .empty-state .msg  { font-size: 1.1rem; margin-top: 12px; }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════
# CONSTANTS
# ══════════════════════════════════════════════

EXERCISE_COUNTS = {
    "Full": {
        "Push":         {"Chest": 4, "Shoulders": 4, "Triceps": 4},
        "Pull":         {"Back": 8, "Biceps": 4},
        "Leg and Core": {"Legs": 4, "Glutes": 2, "Hamstrings": 2, "Calves": 2, "Core": 2},
    },
    "Half": {
        "Push":         {"Chest": 2, "Shoulders": 2, "Triceps": 2},
        "Pull":         {"Back": 4, "Biceps": 2},
        "Leg and Core": {"Legs": 2, "Glutes": 1, "Hamstrings": 1, "Calves": 1, "Core": 1},
    },
}

SETS_REPS = {
    "Full": (4, 12),
    "Half": (4, 10),
}

WEEKLY_PATTERNS = {
    "Push / Pull / Legs / Rest / Push / Pull / Rest": [
        "Push", "Pull", "Leg and Core", "Rest", "Push", "Pull", "Rest"
    ],
    "Push / Pull / Legs / Rest / Rest / Push / Pull": [
        "Push", "Pull", "Leg and Core", "Rest", "Rest", "Push", "Pull"
    ],
    "Custom Pattern": None,
}

CLASS_OPTIONS = ["Push", "Pull", "Leg and Core", "Rest"]
DAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Difficulty levels unlocked per client fitness level
DIFFICULTY_ALLOWED = {
    "Beginner":     ["Beginner"],
    "Intermediate": ["Beginner", "Intermediate"],
    "Advanced":     ["Beginner", "Intermediate", "Advanced"],
}

# File paths (relative, works locally and on Streamlit Cloud)
DATA_DIR         = "data"
EXERCISES_PATH   = os.path.join(DATA_DIR, "exercises.csv")
CLIENTS_PATH     = os.path.join(DATA_DIR, "clients.csv")
ROUTINES_PATH    = os.path.join(DATA_DIR, "routines.csv")

CLIENTS_COLS = ["client_name", "fitness_level", "goal", "equipment",
                "limitation_notes", "date_created"]

ROUTINES_COLS = ["routine_id", "client_name", "date_generated", "workout_day",
                 "workout_class", "workout_size", "exercise_name", "muscle_group",
                 "equipment", "difficulty", "sets", "reps", "form_tip"]

# Form coach lookup tables
COMMON_MISTAKES = {
    "Chest":      "avoid flaring elbows too wide — keep them at ~45° from your torso",
    "Shoulders":  "avoid shrugging the traps — keep them packed down throughout",
    "Triceps":    "avoid letting elbows flare out — keep them close to the body",
    "Back":       "avoid rounding the lower back — maintain a neutral spine",
    "Biceps":     "avoid swinging the body — momentum steals work from the biceps",
    "Traps":      "avoid rolling the shoulders — straight up and down only",
    "Legs":       "avoid letting knees cave inward — keep them tracking over the toes",
    "Glutes":     "avoid hyperextending the lower back — squeeze glutes and stop there",
    "Hamstrings": "avoid rounding the back — hinge at the hips with a neutral spine",
    "Calves":     "avoid cutting range of motion short — go all the way up and down",
    "Core":       "avoid holding your breath — exhale on exertion and keep breathing",
}
BEGINNER_ADVICE = {
    "Beginner":     "Start light to perfect form before adding weight. 2-3 sessions per week is ideal.",
    "Intermediate": "Focus on progressive overload — add weight or an extra rep each week.",
    "Advanced":     "Track sessions carefully and consider periodization to keep making gains.",
}


# ══════════════════════════════════════════════
# DATA HELPERS  (CSV read / write)
# ══════════════════════════════════════════════

def ensure_data_dir():
    """Create the data/ folder if it does not exist."""
    os.makedirs(DATA_DIR, exist_ok=True)


def load_exercises():
    """Load the exercise database. Returns None if the file is missing."""
    if not os.path.exists(EXERCISES_PATH):
        return None
    return pd.read_csv(EXERCISES_PATH)


def load_clients():
    """Load clients CSV, creating an empty one if it does not exist."""
    ensure_data_dir()
    if not os.path.exists(CLIENTS_PATH):
        df = pd.DataFrame(columns=CLIENTS_COLS)
        df.to_csv(CLIENTS_PATH, index=False)
    return pd.read_csv(CLIENTS_PATH)


def save_client(name, fitness_level, goal, equipment, notes):
    """Append a new client row to clients.csv. Returns True on success."""
    df = load_clients()
    # Prevent duplicate names (case-insensitive)
    if name.strip().lower() in df["client_name"].str.lower().values:
        return False
    new_row = {
        "client_name":      name.strip(),
        "fitness_level":    fitness_level,
        "goal":             goal,
        "equipment":        equipment,
        "limitation_notes": notes.strip(),
        "date_created":     str(date.today()),
    }
    df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
    df.to_csv(CLIENTS_PATH, index=False)
    return True


def load_routines():
    """Load routines CSV, creating an empty one if it does not exist."""
    ensure_data_dir()
    if not os.path.exists(ROUTINES_PATH):
        df = pd.DataFrame(columns=ROUTINES_COLS)
        df.to_csv(ROUTINES_PATH, index=False)
    return pd.read_csv(ROUTINES_PATH)


def save_routine(routine_rows: list[dict]):
    """Append a list of exercise rows to routines.csv."""
    df_existing = load_routines()
    df_new      = pd.DataFrame(routine_rows)
    df_combined = pd.concat([df_existing, df_new], ignore_index=True)
    df_combined.to_csv(ROUTINES_PATH, index=False)


def next_routine_id():
    """Return the next sequential routine ID as a zero-padded string."""
    df = load_routines()
    if df.empty or "routine_id" not in df.columns:
        return "R001"
    existing = df["routine_id"].dropna().astype(str)
    nums = []
    for rid in existing:
        try:
            nums.append(int(rid.replace("R", "")))
        except ValueError:
            pass
    return f"R{(max(nums) + 1) if nums else 1:03d}"


# ══════════════════════════════════════════════
# WORKOUT GENERATION LOGIC
# ══════════════════════════════════════════════

def pick_exercises(df_ex, workout_class, size, equipment_filter, client_fitness_level):
    """
    Randomly select exercises for one workout session.

    Priority of filters:
    1. Workout class
    2. Equipment filter (from client profile or override)
    3. Difficulty levels allowed for the client fitness level
    If the filtered pool is too small for a muscle group, fall back
    to the unfiltered pool for that group and record a warning.
    """
    target             = EXERCISE_COUNTS[size][workout_class]
    sets, reps         = SETS_REPS[size]
    allowed_diff       = DIFFICULTY_ALLOWED.get(client_fitness_level, ["Beginner","Intermediate","Advanced"])
    rows               = []
    used_names         = set()
    fallback_warnings  = []

    for muscle_group, count in target.items():
        pool = df_ex[
            (df_ex["class"] == workout_class) &
            (df_ex["muscle_group"] == muscle_group)
        ].copy()

        if equipment_filter != "All":
            pool = pool[pool["equipment"] == equipment_filter]

        pool = pool[pool["difficulty"].isin(allowed_diff)]
        pool = pool[~pool["name"].isin(used_names)]

        # Fallback if not enough exercises after filtering
        if len(pool) < count:
            fallback = df_ex[
                (df_ex["class"] == workout_class) &
                (df_ex["muscle_group"] == muscle_group) &
                (~df_ex["name"].isin(used_names))
            ]
            if len(fallback) >= 1:
                fallback_warnings.append(muscle_group)
                pool = fallback

        n = min(count, len(pool))
        if n == 0:
            continue

        selected = pool.sample(n=n, random_state=None).copy()
        selected["Sets"] = sets
        selected["Reps"] = reps
        used_names.update(selected["name"].tolist())
        rows.append(selected)

    if not rows:
        return None, fallback_warnings

    return pd.concat(rows, ignore_index=True), fallback_warnings


def generate_full_routine(df_ex, num_days, workout_size, workout_class,
                           weekly_pattern_key, custom_pattern,
                           client_fitness_level, client_equipment):
    """
    Orchestrate routine generation for 1 Day or 1 Week.
    Returns a list of dicts: {day, class, df, warnings}
    """
    routines = []

    if num_days == "1 Day":
        chosen_class = workout_class
        if chosen_class == "Random":
            chosen_class = random.choice(["Push", "Pull", "Leg and Core"])
        day_df, warns = pick_exercises(df_ex, chosen_class, workout_size,
                                       client_equipment, client_fitness_level)
        routines.append({"day": None, "class": chosen_class,
                          "df": day_df, "warnings": warns})

    else:  # 1 Week
        pattern = (
            custom_pattern
            if weekly_pattern_key == "Custom Pattern" and custom_pattern
            else WEEKLY_PATTERNS[weekly_pattern_key]
        )
        for day_name, day_class in zip(DAY_NAMES, pattern):
            if day_class == "Rest":
                routines.append({"day": day_name, "class": "Rest",
                                  "df": None, "warnings": []})
            else:
                day_df, warns = pick_exercises(df_ex, day_class, workout_size,
                                               client_equipment, client_fitness_level)
                routines.append({"day": day_name, "class": day_class,
                                  "df": day_df, "warnings": warns})
    return routines


def routine_to_save_rows(routines, workout_size, client_name, routine_id):
    """
    Convert routine list into flat rows ready to append to routines.csv.
    """
    rows = []
    sets, reps = SETS_REPS[workout_size]
    today = str(date.today())

    for entry in routines:
        day_label = entry["day"] if entry["day"] else "Day 1"
        day_class = entry["class"]
        day_df    = entry["df"]

        if day_class == "Rest" or day_df is None:
            rows.append({
                "routine_id":     routine_id,
                "client_name":    client_name,
                "date_generated": today,
                "workout_day":    day_label,
                "workout_class":  "Rest",
                "workout_size":   workout_size,
                "exercise_name":  "Rest Day",
                "muscle_group":   "-",
                "equipment":      "-",
                "difficulty":     "-",
                "sets":           "-",
                "reps":           "-",
                "form_tip":       "-",
            })
            continue

        for _, row in day_df.iterrows():
            rows.append({
                "routine_id":     routine_id,
                "client_name":    client_name,
                "date_generated": today,
                "workout_day":    day_label,
                "workout_class":  day_class,
                "workout_size":   workout_size,
                "exercise_name":  row["name"],
                "muscle_group":   row["muscle_group"],
                "equipment":      row["equipment"],
                "difficulty":     row["difficulty"],
                "sets":           sets,
                "reps":           reps,
                "form_tip":       row["form_tip"],
            })
    return rows


# ══════════════════════════════════════════════
# DISPLAY HELPERS
# ══════════════════════════════════════════════

def format_routine_table(day_df):
    """Clean display DataFrame for st.dataframe."""
    cols = ["name", "muscle_group", "equipment", "difficulty", "Sets", "Reps", "form_tip"]
    display = day_df[cols].copy()
    display.columns = ["Exercise", "Muscle Group", "Equipment",
                        "Difficulty", "Sets", "Reps", "Form Tip"]
    display.index = range(1, len(display) + 1)
    return display


def summary_stats(day_df, size):
    """Return totals and equipment list for one workout day."""
    sets, reps = SETS_REPS[size]
    total_ex   = len(day_df)
    total_sets = total_ex * sets
    total_reps = total_sets * reps
    equip      = ", ".join(sorted(day_df["equipment"].unique()))
    return total_ex, total_sets, total_reps, equip


def display_routine_entries(routines, size, n_days, all_exercises_combined_list):
    """
    Render each day's workout table.
    Appends day DataFrames to all_exercises_combined_list (modified in place).
    """
    for entry in routines:
        day_label = entry["day"]
        day_class = entry["class"]
        day_df    = entry["df"]
        day_warns = entry.get("warnings", [])

        if n_days == "1 Week":
            st.markdown(
                f"<div class='day-badge'>📅 {day_label}</div>",
                unsafe_allow_html=True
            )

        if day_class == "Rest" or day_df is None:
            st.markdown(
                "<div class='rest-day'>🛌 Rest Day — Recovery is part of the plan.</div>",
                unsafe_allow_html=True
            )
            st.markdown("")
            continue

        if day_warns:
            st.info(
                f"ℹ️ Limited exercises available for: **{', '.join(day_warns)}**. "
                "Fell back to the full pool for those muscle groups."
            )

        col_a, col_b = st.columns([3, 1])
        with col_a:
            st.markdown(f"### {day_class.upper()} — {size.upper()} SET")
        with col_b:
            s, r = SETS_REPS[size]
            st.markdown(
                f"<div style='text-align:right;color:#888;font-family:Inter,sans-serif;"
                f"font-size:0.85rem;padding-top:10px;'>{s} sets × {r} reps</div>",
                unsafe_allow_html=True
            )

        total_ex, total_sets, total_reps, equip = summary_stats(day_df, size)
        c1, c2, c3, c4 = st.columns(4)
        for col, val, lbl in [
            (c1, total_ex,   "Exercises"),
            (c2, total_sets, "Total Sets"),
            (c3, total_reps, "Total Reps"),
            (c4, equip,      "Equipment"),
        ]:
            font_size = "1rem;padding-top:4px;" if lbl == "Equipment" else "2.2rem"
            col.markdown(
                f"<div class='metric-card'>"
                f"<div class='metric-value' style='font-size:{font_size}'>{val}</div>"
                f"<div class='metric-label'>{lbl}</div>"
                f"</div>",
                unsafe_allow_html=True
            )

        st.markdown("")
        st.dataframe(format_routine_table(day_df), use_container_width=True)
        all_exercises_combined_list.append(day_df.copy())
        st.markdown("---")


def expand_form_tip(muscle_group, difficulty, base_tip):
    """Rule-based form coach: returns (tip, common_mistake, advice)."""
    mistake = COMMON_MISTAKES.get(muscle_group, "avoid using momentum — control every rep")
    advice  = BEGINNER_ADVICE.get(difficulty, BEGINNER_ADVICE["Beginner"])
    return base_tip, mistake, advice


def form_coach_section(all_exercises_combined_list, key_suffix=""):
    """Render the AI Form Coach widget below a routine."""
    st.markdown("## 🧠 AI Form Coach")
    st.info("Select any exercise from the routine to get personalised coaching cues.")

    if not all_exercises_combined_list:
        return

    combined_df = (
        pd.concat(all_exercises_combined_list, ignore_index=True)
        .drop_duplicates(subset="name")
    )
    selected = st.selectbox(
        "Choose an exercise:",
        options=combined_df["name"].tolist(),
        key=f"coach_select_{key_suffix}",
    )
    if not selected:
        return

    row          = combined_df[combined_df["name"] == selected].iloc[0]
    base_tip     = row["form_tip"]
    muscle_group = row["muscle_group"]
    difficulty   = row["difficulty"]

    st.markdown(
        f"**{selected}** &nbsp;|&nbsp; "
        f"<span style='color:#888'>{muscle_group} · {row['equipment']} · {difficulty}</span>",
        unsafe_allow_html=True
    )

    if st.button("💡 Explain Form Tip", key=f"coach_btn_{key_suffix}"):
        tip, mistake, advice = expand_form_tip(muscle_group, difficulty, base_tip)
        st.markdown(f"""
<div class='coach-box'>
    <h4>🏋️ Coaching Breakdown — {selected.upper()}</h4>
    <div class='coach-section'>
        <div class='coach-label'>Main Cue</div>
        <div class='coach-text'>✅ {tip}</div>
    </div>
    <div class='coach-section'>
        <div class='coach-label'>Common Mistake to Avoid</div>
        <div class='coach-text'>⚠️ For {muscle_group} exercises, {mistake}.</div>
    </div>
    <div class='coach-section'>
        <div class='coach-label'>Coaching Advice ({difficulty})</div>
        <div class='coach-text'>📌 {advice}</div>
    </div>
</div>
""", unsafe_allow_html=True)


def df_to_csv_bytes(df):
    """Convert a DataFrame to UTF-8 CSV bytes for download."""
    buf = io.StringIO()
    df.to_csv(buf, index=False)
    return buf.getvalue().encode("utf-8")


# ══════════════════════════════════════════════
# SESSION STATE INIT
# ══════════════════════════════════════════════
for key, default in [
    ("gen_routines",  None),
    ("gen_meta",      None),
    ("client_saved",  False),
]:
    if key not in st.session_state:
        st.session_state[key] = default


# ══════════════════════════════════════════════
# APP HEADER
# ══════════════════════════════════════════════
st.markdown("<h1>💪 ROUTINE MASTER</h1>", unsafe_allow_html=True)
st.markdown(
    "<p style='color:#888;font-family:Inter,sans-serif;font-size:1rem;margin-top:-10px;"
    "margin-bottom:20px;'>"
    "Trainer management tool — generate, save, and review client workout plans.</p>",
    unsafe_allow_html=True
)

# Load exercises once (needed in Tab 1)
df_exercises = load_exercises()
if df_exercises is None:
    st.error(
        "❌ Exercise database not found. "
        "Make sure **data/exercises.csv** exists in the project folder."
    )
    st.stop()

# ══════════════════════════════════════════════
# MAIN TABS
# ══════════════════════════════════════════════
tab_gen, tab_clients, tab_dashboard = st.tabs([
    "🏋️  Generate Workout",
    "👤  Clients",
    "📊  Trainer Dashboard",
])


# ╔══════════════════════════════════════════════════════════════╗
# ║  TAB 1 — GENERATE WORKOUT                                   ║
# ╚══════════════════════════════════════════════════════════════╝
with tab_gen:

    st.markdown("## Generate Workout")

    # ── Left column: client selection / creation ──
    # ── Right column: workout settings ───────────
    left_col, right_col = st.columns([1, 1], gap="large")

    # ────────────────────────────────────────────
    # LEFT: CLIENT SELECTION
    # ────────────────────────────────────────────
    with left_col:
        st.markdown("### 👤 Client")

        df_clients = load_clients()
        client_names = df_clients["client_name"].tolist() if not df_clients.empty else []

        mode = st.radio(
            "Client mode",
            ["Select existing client", "Create new client"],
            horizontal=True,
            label_visibility="collapsed",
        )

        # ── SELECT EXISTING CLIENT ──────────────
        if mode == "Select existing client":
            if not client_names:
                st.warning("No clients yet. Switch to **Create new client** to add one.")
                selected_client_row = None
            else:
                chosen_name = st.selectbox("Select client", options=client_names)
                selected_client_row = df_clients[
                    df_clients["client_name"] == chosen_name
                ].iloc[0]

                # Display selected client card
                st.markdown(
                    f"<div class='profile-bar'>"
                    f"<span>{selected_client_row['client_name']}</span>"
                    f" &nbsp;·&nbsp; Level: <span>{selected_client_row['fitness_level']}</span>"
                    f" &nbsp;·&nbsp; Goal: <span>{selected_client_row['goal']}</span>"
                    f" &nbsp;·&nbsp; Equipment: <span>{selected_client_row['equipment']}</span>"
                    f"</div>",
                    unsafe_allow_html=True
                )

                notes = str(selected_client_row.get("limitation_notes", "")).strip()
                if notes and notes.lower() not in ("nan", "none", ""):
                    st.warning(f"⚠️ **Limitation / Injury Notes:** {notes}")

        # ── CREATE NEW CLIENT ───────────────────
        else:
            with st.form("new_client_form", clear_on_submit=True):
                st.markdown("#### New Client Details")
                new_name    = st.text_input("Client Name", placeholder="e.g. Alex Johnson")
                new_level   = st.selectbox("Fitness Level",
                                           ["Beginner", "Intermediate", "Advanced"])
                new_goal    = st.selectbox("Goal",
                                           ["General Fitness", "Fat Loss",
                                            "Strength", "Muscle Gain"])
                new_equip   = st.selectbox("Available Equipment",
                                           ["All", "Bodyweight", "Dumbbell",
                                            "Barbell", "Machine", "Cable"])
                new_notes   = st.text_area("Limitations / Injury Notes (optional)",
                                            placeholder="e.g. No overhead pressing", height=70)
                submitted = st.form_submit_button("💾 Save Client")

            if submitted:
                if not new_name.strip():
                    st.error("Please enter a client name.")
                else:
                    ok = save_client(new_name, new_level, new_goal, new_equip, new_notes)
                    if ok:
                        st.success(f"✅ Client **{new_name.strip()}** saved!")
                        st.session_state.client_saved = True
                    else:
                        st.error(f"A client named **{new_name.strip()}** already exists.")

            # After saving, pre-select the new client for generation below
            df_clients   = load_clients()
            client_names = df_clients["client_name"].tolist()
            if client_names:
                chosen_name = client_names[-1]   # most recently added
                selected_client_row = df_clients[
                    df_clients["client_name"] == chosen_name
                ].iloc[0]
            else:
                selected_client_row = None

    # ────────────────────────────────────────────
    # RIGHT: WORKOUT SETTINGS
    # ────────────────────────────────────────────
    with right_col:
        st.markdown("### ⚙️ Workout Settings")

        num_days     = st.radio("Number of Days", ["1 Day", "1 Week"], horizontal=True)
        workout_size = st.radio("Workout Size",   ["Full", "Half"],    horizontal=True)

        if num_days == "1 Day":
            workout_class      = st.selectbox("Workout Class",
                                              ["Push", "Pull", "Leg and Core", "Random"])
            weekly_pattern_key = None
            custom_pattern     = None
        else:
            workout_class      = None
            weekly_pattern_key = st.selectbox("Weekly Pattern",
                                              list(WEEKLY_PATTERNS.keys()))
            if weekly_pattern_key == "Custom Pattern":
                st.markdown(
                    "<div style='color:#f5a623;font-family:Bebas Neue,sans-serif;"
                    "letter-spacing:1px;font-size:0.95rem;margin:6px 0 2px;'>"
                    "Build Your Week</div>",
                    unsafe_allow_html=True,
                )
                custom_pattern = []
                day_defaults   = ["Push", "Pull", "Leg and Core", "Rest",
                                   "Push", "Pull", "Rest"]
                day_cols = st.columns(7)
                for i, (day_name, col) in enumerate(zip(DAY_NAMES, day_cols)):
                    with col:
                        chosen = st.selectbox(
                            day_name[:3],   # Mon, Tue …
                            options=CLASS_OPTIONS,
                            index=CLASS_OPTIONS.index(day_defaults[i]),
                            key=f"cd_{i}",
                        )
                        custom_pattern.append(chosen)
            else:
                custom_pattern = None

        st.markdown("")
        gen_btn   = st.button("🏋️ Generate Routine",  use_container_width=True)
        regen_btn = st.button("🔀 Regenerate",         use_container_width=True)

    st.markdown("---")

    # ────────────────────────────────────────────
    # GENERATE LOGIC
    # ────────────────────────────────────────────
    if (gen_btn or regen_btn) and selected_client_row is not None:
        c_equip = str(selected_client_row["equipment"])
        c_level = str(selected_client_row["fitness_level"])

        routines = generate_full_routine(
            df_exercises, num_days, workout_size, workout_class,
            weekly_pattern_key, custom_pattern, c_level, c_equip
        )

        # Auto-save to routines.csv
        rid  = next_routine_id()
        rows = routine_to_save_rows(
            routines, workout_size,
            str(selected_client_row["client_name"]), rid
        )
        save_routine(rows)

        # Store in session state for display
        st.session_state.gen_routines = routines
        st.session_state.gen_meta = {
            "size":         workout_size,
            "num_days":     num_days,
            "client_name":  str(selected_client_row["client_name"]),
            "fitness_level":str(selected_client_row["fitness_level"]),
            "goal":         str(selected_client_row["goal"]),
            "notes":        str(selected_client_row.get("limitation_notes", "")),
            "routine_id":   rid,
        }

    elif (gen_btn or regen_btn) and selected_client_row is None:
        st.warning("Please select or create a client before generating a routine.")

    # ────────────────────────────────────────────
    # DISPLAY GENERATED ROUTINE
    # ────────────────────────────────────────────
    if st.session_state.gen_routines:
        meta     = st.session_state.gen_meta
        routines = st.session_state.gen_routines
        size     = meta["size"]
        n_days   = meta["num_days"]

        # Client profile summary strip
        st.markdown(
            f"<div class='profile-bar'>"
            f"👤 <span>{meta['client_name']}</span> &nbsp;·&nbsp; "
            f"Level: <span>{meta['fitness_level']}</span> &nbsp;·&nbsp; "
            f"Goal: <span>{meta['goal']}</span> &nbsp;·&nbsp; "
            f"Routine ID: <span>{meta['routine_id']}</span>"
            f"</div>",
            unsafe_allow_html=True
        )

        notes = str(meta.get("notes", "")).strip()
        if notes and notes.lower() not in ("nan", "none", ""):
            st.warning(f"⚠️ **Client Limitations:** {notes}")

        # Per-day routine tables
        all_ex = []
        display_routine_entries(routines, size, n_days, all_ex)

        # ── Export button ────────────────────────
        if all_ex:
            st.markdown("### 📥 Export This Routine")
            df_routines_all = load_routines()
            this_routine    = df_routines_all[
                df_routines_all["routine_id"] == meta["routine_id"]
            ]
            st.download_button(
                label="⬇️ Download as CSV",
                data=df_to_csv_bytes(this_routine),
                file_name="routine_master_workout_plan.csv",
                mime="text/csv",
            )
            st.markdown("---")

        # ── AI Form Coach ────────────────────────
        form_coach_section(all_ex, key_suffix="gen")

    else:
        st.markdown(
            "<div class='empty-state'>"
            "<div class='icon'>💪</div>"
            "<div class='msg'>Select a client and hit <strong>Generate Routine</strong> to get started.</div>"
            "</div>",
            unsafe_allow_html=True
        )


# ╔══════════════════════════════════════════════════════════════╗
# ║  TAB 2 — CLIENTS                                            ║
# ╚══════════════════════════════════════════════════════════════╝
with tab_clients:

    st.markdown("## Clients")

    df_clients = load_clients()

    if df_clients.empty:
        st.markdown(
            "<div class='empty-state'>"
            "<div class='icon'>👤</div>"
            "<div class='msg'>No clients yet. Go to <strong>Generate Workout</strong> "
            "and create your first client.</div>"
            "</div>",
            unsafe_allow_html=True
        )
    else:
        # ── All clients table ────────────────────
        st.markdown("### All Clients")
        display_clients = df_clients.copy()
        display_clients.columns = [c.replace("_", " ").title()
                                    for c in display_clients.columns]
        st.dataframe(display_clients, use_container_width=True, hide_index=True)

        st.markdown("---")

        # ── Select a client to inspect ───────────
        st.markdown("### Client Detail")
        chosen = st.selectbox(
            "Select a client to view",
            options=df_clients["client_name"].tolist(),
            key="clients_tab_select",
        )
        client_row = df_clients[df_clients["client_name"] == chosen].iloc[0]

        # Profile card
        st.markdown(
            f"<div class='profile-bar'>"
            f"<span>{client_row['client_name']}</span>"
            f" &nbsp;·&nbsp; Level: <span>{client_row['fitness_level']}</span>"
            f" &nbsp;·&nbsp; Goal: <span>{client_row['goal']}</span>"
            f" &nbsp;·&nbsp; Equipment: <span>{client_row['equipment']}</span>"
            f" &nbsp;·&nbsp; Member since: <span>{client_row.get('date_created','—')}</span>"
            f"</div>",
            unsafe_allow_html=True
        )
        notes = str(client_row.get("limitation_notes", "")).strip()
        if notes and notes.lower() not in ("nan", "none", ""):
            st.warning(f"⚠️ **Limitation / Injury Notes:** {notes}")

        # ── Client routine history ───────────────
        df_routines = load_routines()
        client_routines = df_routines[
            df_routines["client_name"] == chosen
        ].copy() if not df_routines.empty else pd.DataFrame()

        if client_routines.empty:
            st.info("No routines generated for this client yet.")
        else:
            st.markdown("### Routine History")

            # Summary table (one row per routine ID)
            summary_cols = ["routine_id", "date_generated", "workout_size", "workout_class"]
            history_summary = (
                client_routines[client_routines["exercise_name"] != "Rest Day"]
                .groupby(["routine_id", "date_generated", "workout_size"])
                .agg(
                    workout_classes=("workout_class", lambda x: ", ".join(sorted(x.unique()))),
                    num_exercises=("exercise_name", "count"),
                )
                .reset_index()
                .rename(columns={
                    "routine_id":      "Routine ID",
                    "date_generated":  "Date",
                    "workout_size":    "Size",
                    "workout_classes": "Classes",
                    "num_exercises":   "Exercises",
                })
                .sort_values("Date", ascending=False)
            )
            st.dataframe(history_summary, use_container_width=True, hide_index=True)

            # ── Select and view a previous routine ─
            st.markdown("### View Previous Routine")
            routine_ids = history_summary["Routine ID"].tolist()
            selected_rid = st.selectbox("Select Routine ID", options=routine_ids,
                                        key="client_routine_select")

            routine_detail = client_routines[
                client_routines["routine_id"] == selected_rid
            ].copy()

            # Display routine detail table
            show_cols = ["workout_day", "workout_class", "exercise_name",
                          "muscle_group", "equipment", "difficulty", "sets", "reps", "form_tip"]
            show_labels = ["Day", "Class", "Exercise", "Muscle Group",
                            "Equipment", "Difficulty", "Sets", "Reps", "Form Tip"]
            detail_display = routine_detail[show_cols].copy()
            detail_display.columns = show_labels
            detail_display.index = range(1, len(detail_display) + 1)
            st.dataframe(detail_display, use_container_width=True)

            # Export selected routine
            st.download_button(
                label=f"⬇️ Export {selected_rid} as CSV",
                data=df_to_csv_bytes(routine_detail),
                file_name=f"routine_master_{chosen.replace(' ','_')}_{selected_rid}.csv",
                mime="text/csv",
                key="client_export_btn",
            )

            # ── Client mini dashboard ────────────
            st.markdown("---")
            st.markdown("### Client Dashboard")

            non_rest = client_routines[client_routines["exercise_name"] != "Rest Day"]
            total_routines  = client_routines["routine_id"].nunique()
            total_exercises = len(non_rest)

            m1, m2 = st.columns(2)
            m1.metric("Routines Generated",   total_routines)
            m2.metric("Total Exercises Generated", total_exercises)

            if not non_rest.empty:
                st.markdown("")
                ch1, ch2 = st.columns(2)

                with ch1:
                    st.markdown("**Exercises by Muscle Group**")
                    muscle_cnt = (
                        non_rest["muscle_group"]
                        .value_counts()
                        .reset_index()
                        .rename(columns={"muscle_group": "Muscle Group", "count": "Count"})
                    )
                    st.bar_chart(muscle_cnt.set_index("Muscle Group"))

                with ch2:
                    st.markdown("**Exercises by Workout Class**")
                    class_cnt = (
                        non_rest["workout_class"]
                        .value_counts()
                        .reset_index()
                        .rename(columns={"workout_class": "Class", "count": "Count"})
                    )
                    st.bar_chart(class_cnt.set_index("Class"))


# ╔══════════════════════════════════════════════════════════════╗
# ║  TAB 3 — TRAINER DASHBOARD                                  ║
# ╚══════════════════════════════════════════════════════════════╝
with tab_dashboard:

    st.markdown("## Trainer Dashboard")
    st.markdown(
        "<div style='font-family:Inter,sans-serif;color:#888;font-size:0.9rem;"
        "border-left:4px solid #f5a623;padding:10px 16px;background:#161616;"
        "border-radius:6px;margin-bottom:20px;line-height:1.6;'>"
        "<strong style='color:#f5a623;'>Business Use Case</strong><br>"
        "Routine Master helps trainers and fitness businesses generate structured workout plans "
        "for multiple clients. It reduces manual planning time, improves programming consistency, "
        "and makes it easier to deliver personalised routines at scale."
        "</div>",
        unsafe_allow_html=True
    )

    df_clients_dash  = load_clients()
    df_routines_dash = load_routines()

    # ── Top-level metrics ────────────────────────
    total_clients  = len(df_clients_dash)
    total_routines = df_routines_dash["routine_id"].nunique() if not df_routines_dash.empty else 0

    non_rest_dash  = (
        df_routines_dash[df_routines_dash["exercise_name"] != "Rest Day"]
        if not df_routines_dash.empty else pd.DataFrame()
    )
    total_exercises = len(non_rest_dash)

    m1, m2, m3 = st.columns(3)
    m1.metric("Total Clients",            total_clients)
    m2.metric("Total Routines Generated", total_routines)
    m3.metric("Total Exercises Generated",total_exercises)

    st.markdown("")

    if df_routines_dash.empty or non_rest_dash.empty:
        st.info("No routine data yet. Generate some workouts in the **Generate Workout** tab.")
    else:
        # ── Clients by fitness level ─────────────
        st.markdown("---")
        st.markdown("### Clients by Fitness Level")
        if not df_clients_dash.empty:
            level_cnt = (
                df_clients_dash["fitness_level"]
                .value_counts()
                .reset_index()
                .rename(columns={"fitness_level": "Fitness Level", "count": "Clients"})
            )
            c1, c2 = st.columns([1, 2])
            with c1:
                st.dataframe(level_cnt, use_container_width=True, hide_index=True)
            with c2:
                st.bar_chart(level_cnt.set_index("Fitness Level"))
        else:
            st.info("No client data yet.")

        # ── Routines by size ─────────────────────
        st.markdown("---")
        st.markdown("### Routines by Workout Size")
        size_cnt = (
            df_routines_dash.groupby("routine_id")["workout_size"]
            .first()
            .value_counts()
            .reset_index()
            .rename(columns={"workout_size": "Size", "count": "Routines"})
        )
        c1, c2 = st.columns([1, 2])
        with c1:
            st.dataframe(size_cnt, use_container_width=True, hide_index=True)
        with c2:
            st.bar_chart(size_cnt.set_index("Size"))

        # ── Routines by workout class ─────────────
        st.markdown("---")
        st.markdown("### Exercise Count by Workout Class")
        class_cnt = (
            non_rest_dash["workout_class"]
            .value_counts()
            .reset_index()
            .rename(columns={"workout_class": "Class", "count": "Exercises"})
        )
        c1, c2 = st.columns([1, 2])
        with c1:
            st.dataframe(class_cnt, use_container_width=True, hide_index=True)
        with c2:
            st.bar_chart(class_cnt.set_index("Class"))

        # ── Equipment usage ───────────────────────
        st.markdown("---")
        st.markdown("### Equipment Usage")
        equip_cnt = (
            non_rest_dash["equipment"]
            .value_counts()
            .reset_index()
            .rename(columns={"equipment": "Equipment", "count": "Exercises"})
        )
        c1, c2 = st.columns([1, 2])
        with c1:
            st.dataframe(equip_cnt, use_container_width=True, hide_index=True)
        with c2:
            st.bar_chart(equip_cnt.set_index("Equipment"))

        # ── Muscle group usage ────────────────────
        st.markdown("---")
        st.markdown("### Muscle Group Usage")
        muscle_cnt = (
            non_rest_dash["muscle_group"]
            .value_counts()
            .reset_index()
            .rename(columns={"muscle_group": "Muscle Group", "count": "Exercises"})
        )
        c1, c2 = st.columns([1, 2])
        with c1:
            st.dataframe(muscle_cnt, use_container_width=True, hide_index=True)
        with c2:
            st.bar_chart(muscle_cnt.set_index("Muscle Group"))


# ══════════════════════════════════════════════
# FOOTER
# ══════════════════════════════════════════════
st.markdown("---")
st.markdown(
    "<p style='text-align:center;color:#333;font-family:Inter,sans-serif;font-size:0.8rem;'>"
    "Routine Master · Business Edition · Built with Streamlit · Stay consistent.</p>",
    unsafe_allow_html=True
)
