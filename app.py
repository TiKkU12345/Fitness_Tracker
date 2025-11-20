import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
from datetime import date
import os

# --------------------
# Config & constants
# --------------------
st.set_page_config(page_title="Fitness Progress Tracker", layout="wide", initial_sidebar_state="expanded")

DATA_FILE = "workout_log.csv"
PLACEHOLDER_IMAGE = "/mnt/data/5492a376-af04-4c95-a8d1-957b8c271ae5.png"  # <-- your uploaded file path

# --------------------
# Premium CSS (Dark + Gold + Glass)
# --------------------
st.markdown(
    """
    <style>
    /* Page background */
    .stApp {
        background: linear-gradient(180deg, #0b0b0b 0%, #0f0f10 100%);
        color: #e9e6e1;
    }

    /* Top bar / title */
    .title {
        font-size:28px;
        font-weight:700;
        color: #f5e6c8;
        letter-spacing: 0.4px;
    }

    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(26,26,26,0.75), rgba(12,12,12,0.75));
        border-right: 1px solid rgba(255, 215, 0, 0.06);
    }

    /* Cards */
    .card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,215,0,0.08);
        border-radius: 12px;
        padding: 18px;
        box-shadow: 0 8px 30px rgba(0,0,0,0.6);
        backdrop-filter: blur(6px);
    }

    .metric {
        font-size:20px;
        color: #f6f0e6;
        font-weight:600;
    }

    .metric-sub {
        color: #cfc4a3;
        font-size:13px;
    }

    /* Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #bb9b3d, #ffd66b);
        color: #0b0b0b;
        font-weight:700;
        border: none;
        padding: 8px 14px;
        border-radius: 10px;
    }

    .danger {
        background: linear-gradient(90deg, #7a1f1f, #c33b3b);
        color: #fff;
        font-weight:700;
        border-radius:10px;
    }

    /* Download button style tweak */
    div.stDownloadButton > button {
        background: transparent;
        border: 1px solid rgba(255,215,0,0.14);
        color: #f6f0e6;
    }

    /* Table look */
    .stDataFrame table {
        background: rgba(255,255,255,0.02);
        color: #efe7da;
    }

    /* Small text */
    .small {
        color: #bfb692;
        font-size:13px;
    }

    /* Improve plot container spacing */
    .plot-container {
        padding: 8px;
        border-radius: 10px;
    }

    </style>
    """,
    unsafe_allow_html=True,
)

# --------------------
# Helper: load/save data
# --------------------
def load_data():
    if os.path.exists(DATA_FILE):
        df = pd.read_csv(DATA_FILE)
        # Try to coerce Date properly
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        return df
    return pd.DataFrame(columns=["Date", "Exercise", "Reps/Time", "Weight", "Notes"])

def save_data(df):
    df.to_csv(DATA_FILE, index=False)

# --------------------
# Initialize session state
# --------------------
if "data" not in st.session_state:
    st.session_state["data"] = load_data()

# --------------------
# Sidebar: entry inputs + premium reset
# --------------------
with st.sidebar:
    st.markdown("<div class='title'>Log Workout</div>", unsafe_allow_html=True)
    st.caption("Add a workout entry — keep weight numeric (e.g. 40) for charts.")

    # Suggest exercises (safe fallback)
    exercise_suggestions = []
    if not st.session_state["data"].empty:
        exercise_suggestions = st.session_state["data"]["Exercise"].dropna().unique().tolist()

    # Exercise input: allow select or new
    if exercise_suggestions:
        exercise = st.selectbox("Choose or Enter Exercise", ["— New Exercise —"] + exercise_suggestions)
        if exercise == "— New Exercise —":
            exercise = st.text_input("New Exercise Name", "").strip().capitalize()
    else:
        exercise = st.text_input("Exercise Name", "").strip().capitalize()

    reps_time = st.text_input("Reps/Time (e.g., 10 reps or 30 min)", "")
    weight = st.text_input("Weight (kg)", "")
    notes = st.text_area("Notes (optional)", "", height=80)

    add_col1, add_col2 = st.columns([1,1])
    with add_col1:
        if st.button("Add Entry", use_container_width=True):
            if exercise and reps_time:
                new_entry = {
                    "Date": pd.to_datetime(date.today()),
                    "Exercise": exercise,
                    "Reps/Time": reps_time,
                    "Weight": weight,
                    "Notes": notes,
                }
                st.session_state["data"] = pd.concat([st.session_state["data"], pd.DataFrame([new_entry])], ignore_index=True)
                save_data(st.session_state["data"])
                st.success("Workout added and saved!")
                st.rerun()

            else:
                st.error("Please fill in at least the exercise name and reps/time.")

    with add_col2:
        # Download (backup) before any destructive action
        if not st.session_state["data"].empty:
            csv_bytes = st.session_state["data"].to_csv(index=False).encode("utf-8")
            st.download_button("Backup CSV", csv_bytes, "workout_backup.csv", mime="text/csv")

    st.markdown("---")

    # Premium Clear All Data section (with confirm)
    st.markdown("### ⚠️ Reset All Progress")
    if st.button("🗑️ Clear All Data", key="clear_primary"):
        st.session_state["confirm_clear"] = True
        st.rerun()


    # Show confirmation UI in sidebar if flagged
    if st.session_state.get("confirm_clear"):
        st.warning("This will permanently delete **ALL** workout logs. This action cannot be undone.")
        c1, c2 = st.columns([1,1])
        with c1:
            if st.button("Yes, delete everything", key="confirm_delete"):
                # delete file
                if os.path.exists(DATA_FILE):
                    os.remove(DATA_FILE)
                # reset session data
                st.session_state["data"] = pd.DataFrame(columns=["Date", "Exercise", "Reps/Time", "Weight", "Notes"])
                # clear any other keys used by the app
                for k in list(st.session_state.keys()):
                    if k not in ("data",):
                        try:
                            del st.session_state[k]
                        except Exception:
                            pass
                st.success("All workout data successfully deleted!")
                st.session_state["confirm_clear"] = False
                st.rerun()

        with c2:
            if st.button("No, keep my data", key="cancel_delete"):
                st.info("Deletion cancelled.")
                st.session_state["confirm_clear"] = False
                st.rerun()


# --------------------
# Main header + top metrics
# --------------------
st.markdown("<div style='display:flex; align-items:center; gap:16px;'>"
            "<div style='font-size:28px; font-weight:700; color:#f5e6c8;'>🏋️ Fitness Progress Tracker</div>"
            "<div style='color:#bfb692; font-size:14px; margin-left:8px;'>Luxury Dark • Black + Gold</div>"
            "</div>", unsafe_allow_html=True)

st.markdown("<div class='small' style='margin-top:6px'>Log workouts, track weight progress, and show premium reports</div>", unsafe_allow_html=True)
st.markdown("<br/>", unsafe_allow_html=True)

# Layout: metrics row
metric_cols = st.columns([1,1,1,2])
with metric_cols[0]:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    total_sessions = len(st.session_state["data"])
    st.markdown(f"<div class='metric'>{total_sessions}</div>", unsafe_allow_html=True)
    st.markdown("<div class='metric-sub'>Total Sessions</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with metric_cols[1]:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    total_weight = st.session_state["data"]["Weight"].apply(pd.to_numeric, errors="coerce").sum()
    st.markdown(f"<div class='metric'>{int(total_weight) if pd.notna(total_weight) else 0}</div>", unsafe_allow_html=True)
    st.markdown("<div class='metric-sub'>Total Weight Lifted (kg)</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with metric_cols[2]:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    avg_weight = st.session_state["data"]["Weight"].apply(pd.to_numeric, errors="coerce").mean()
    avg_display = f'{avg_weight:.1f}' if pd.notna(avg_weight) else "—"
    st.markdown(f"<div class='metric'>{avg_display}</div>", unsafe_allow_html=True)
    st.markdown("<div class='metric-sub'>Avg Weight per Entry (kg)</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

with metric_cols[3]:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    recent = st.session_state["data"].sort_values("Date", ascending=False).head(1)
    if not recent.empty and pd.notna(recent.iloc[0]["Date"]):
        recent_date = pd.to_datetime(recent.iloc[0]["Date"]).strftime("%d %b %Y")
        recent_desc = f'{recent.iloc[0]["Exercise"]} • {recent_date}'
    else:
        recent_desc = "No recent activity"
    st.markdown(f"<div style='font-weight:700; color:#f5e6c8;'>{recent_desc}</div>", unsafe_allow_html=True)
    st.markdown("<div class='metric-sub'>Most Recent</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<br/>", unsafe_allow_html=True)

# --------------------
# Main content: left = log + table, right = charts + photo
# --------------------
left, right = st.columns([1.3, 1])

# Left: workout log table and download
with left:
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Workout Log")
    if st.session_state["data"].empty:
        st.info("No workouts logged yet! Use the sidebar to start logging.")
    else:
        # show a nicely formatted dataframe
        df_show = st.session_state["data"].copy()
        # ensure date formatting
        if "Date" in df_show.columns:
            df_show["Date"] = pd.to_datetime(df_show["Date"], errors="coerce").dt.strftime("%Y-%m-%d")
        st.dataframe(df_show.reset_index(drop=True), height=320)

        # CSV download
        csv_bytes = st.session_state["data"].to_csv(index=False).encode("utf-8")
        st.download_button("Download Workout Log", csv_bytes, "workout_log.csv", mime="text/csv")

    st.markdown("</div>", unsafe_allow_html=True)

# Right: plots and progress photo
with right:
    st.markdown("<div class='card plot-container'>", unsafe_allow_html=True)
    st.subheader("Progress Visualization")

    if st.session_state["data"].empty:
        st.info("No data to plot yet.")
    else:
        unique_ex = st.session_state["data"]["Exercise"].dropna().unique().tolist()
        if not unique_ex:
            st.info("No exercise entries to visualize.")
        else:
            exercise_to_plot = st.selectbox("Select an Exercise to Visualize:", unique_ex, key="plot_ex")
            exercise_data = st.session_state["data"][st.session_state["data"]["Exercise"] == exercise_to_plot].copy()

            if not exercise_data.empty:
                exercise_data["Date"] = pd.to_datetime(exercise_data["Date"], errors="coerce")
                exercise_data = exercise_data.sort_values("Date")
                exercise_data["Weight"] = pd.to_numeric(exercise_data["Weight"], errors="coerce")

                # Plot using matplotlib with dark style
                plt.style.use('dark_background')
                fig, ax = plt.subplots(figsize=(6,3))
                ax.plot(exercise_data["Date"], exercise_data["Weight"], marker="o", linewidth=2)
                ax.set_title(f"{exercise_to_plot} - Weight Progress", color="#f5e6c8")
                ax.set_xlabel("Date", color="#d6caa1")
                ax.set_ylabel("Weight (kg)", color="#d6caa1")
                ax.grid(True, alpha=0.2)
                for label in ax.get_xticklabels():
                    label.set_rotation(30)
                    label.set_color("#cfc4a3")
                for label in ax.get_yticklabels():
                    label.set_color("#cfc4a3")
                st.pyplot(fig, clear_figure=True)
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    # Progress Photo section - using uploaded or placeholder
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Progress Photos")
    uploaded_file = st.file_uploader("Upload a progress photo", type=["png", "jpg", "jpeg"], key="photo_uploader")
    if uploaded_file:
        st.image(uploaded_file, caption=f"Uploaded on {date.today()}", use_column_width=True)
        st.success("Photo uploaded successfully!")
    else:
        # show placeholder if exists
        if os.path.exists(PLACEHOLDER_IMAGE):
            st.image(PLACEHOLDER_IMAGE, caption="Sample progress photo (placeholder)", use_column_width=True)
            st.write("<div class='small'>You can replace this file at: <code>/mnt/data/</code></div>", unsafe_allow_html=True)
        else:
            st.info("No sample image available. Upload your own photo to preview here.")
    st.markdown("</div>", unsafe_allow_html=True)

# --------------------
# Footer / small tips
# --------------------
st.markdown("<br/>", unsafe_allow_html=True)
st.markdown("<div class='small'>Tip: Keep the weight field numeric for accurate charts (e.g., use 40 not '40 kg').</div>", unsafe_allow_html=True)
