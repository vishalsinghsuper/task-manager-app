import streamlit as st
import datetime

# --- APP CONFIGURATION ---
st.set_page_config(page_title="Task Badger Pro", page_icon="🦡", layout="centered")

# --- INITIALIZE SESSION STATE (DATABASE) ---
if "tasks" not in st.session_state:
    st.session_state.tasks = []
if "notes" not in st.session_state:
    st.session_state.notes = []
if "points" not in st.session_state:
    st.session_state.points = 0
if "streak" not in st.session_state:
    st.session_state.streak = 0
if "badges" not in st.session_state:
    st.session_state.badges = []

# --- HELPER FUNCTIONS ---
def add_task(title, points_worth, due_date=None):
    if title:
        st.session_state.tasks.append({
            "id": len(st.session_state.tasks),
            "title": title,
            "points": points_worth,
            "completed": False,
            "due_date": due_date  # Stores the deadline if provided
        })
        st.toast("Task added successfully! Go get 'em!", icon="📝")

def complete_task(index):
    if not st.session_state.tasks[index]["completed"]:
        st.session_state.tasks[index]["completed"] = True
        pts = st.session_state.tasks[index]["points"]
        st.session_state.points += pts
        st.session_state.streak += 1
        
        # Gamification & Badge Logic
        st.balloons()
        st.toast(f"Awesome job! You earned {pts} points!", icon="🔥")
        
        # Check for badge unlocks
        if st.session_state.points >= 50 and "Bronze Badger" not in st.session_state.badges:
            st.session_state.badges.append("Bronze Badger 🥉")
            st.success("🎉 UNLOCKED: Bronze Badger Badge (Hit 50 points)!")
        if st.session_state.streak >= 5 and "Streak Master" not in st.session_state.badges:
            st.session_state.badges.append("Streak Master 🔥")
            st.success("🎉 UNLOCKED: Streak Master Badge (5 Task Streak)!")

# --- UI DISPLAY ---
st.title("🦡 Task Badger Pro")
st.write("Gamify your life, manage deadlines, and log your thoughts.")

# --- SCOREBOARD SIDEBAR ---
with st.sidebar:
    st.header("🏆 Your Stats")
    st.metric(label="Total Points", value=f"{st.session_state.points} XP")
    st.metric(label="Current Streak", value=f"{st.session_state.streak} Tasks")
    
    st.markdown("---")
    st.subheader("🏅 Unlocked Badges")
    if st.session_state.badges:
        for badge in st.session_state.badges:
            st.info(badge)
    else:
        st.caption("No badges yet. Complete tasks to earn them!")

# --- SETUP TABS FOR CLEAN NAVIGATION ---
tab1, tab2 = st.tabs(["📋 Tasks & Reminders", "📓 Scratchpad Notes"])

# ==========================================
# TAB 1: TASKS & REMINDERS
# ==========================================
with tab1:
    st.subheader("➕ Create a New Task / Reminder")
    with st.form("task_form", clear_on_submit=True):
        task_title = st.text_input("What do you need to do?", placeholder="e.g., Submit project assignment")
        
        col_a, col_b = st.columns(2)
        with col_a:
            difficulty = st.selectbox("Task Difficulty", ["Easy (10 XP)", "Medium (20 XP)", "Hard (30 XP)"])
        with col_b:
            # New One-Time Reminder Deadline feature
            has_deadline = st.checkbox("Set a deadline/reminder date?")
            due_date = st.date_input("Deadline Date", datetime.date.today()) if has_deadline else None
            
        # Map difficulty to points
        pts_map = {"Easy (10 XP)": 10, "Medium (20 XP)": 20, "Hard (30 XP)": 30}
        
        submitted = st.form_submit_button("Add Task")
        if submitted:
            add_task(task_title, pts_map[difficulty], due_date)

    # --- TASK LIST DISPLAY ---
    st.subheader("📋 Your To-Do List")
    active_tasks = [t for t in st.session_state.tasks if not t["completed"]]
    completed_tasks = [t for t in st.session_state.tasks if t["completed"]]

    if not active_tasks:
        st.info("No active tasks! Add one above to start your streak. 🦡")
    else:
        for task in active_tasks:
            col1, col2 = st.columns([0.75, 0.25])
            with col1:
                # If the task has a reminder deadline, format and highlight it
                if task["due_date"]:
                    today = datetime.date.today()
                    formatted_date = task["due_date"].strftime("%b %d, %Y")
                    
                    # Highlight if overdue or due today
                    if task["due_date"] < today:
                        date_display = f"⚠️ **Overdue: {formatted_date}**"
                    elif task["due_date"] == today:
                        date_display = f"⏰ **Due Today!**"
                    else:
                        date_display = f"📅 Due: {formatted_date}"
                    
                    st.write(f"**{task['title']}** ({task['points']} XP)  \n*{date_display}*")
                else:
                    st.write(f"**{task['title']}** ({task['points']} XP)")
                    
            with col2:
                if st.button("Complete", key=f"btn_{task['id']}"):
                    complete_task(task['id'])
                    st.rerun()

    # --- COMPLETED TASKS HISTORY ---
    if completed_tasks:
        st.markdown("---")
        with st.expander("✅ View Completed Tasks"):
            for task in completed_tasks:
                st.write(f"~~{task['title']}~~ (+{task['points']} XP)")

# ==========================================
# TAB 2: SCRATCHPAD NOTES
# ==========================================
with tab2:
    st.subheader("📓 Quick Scratchpad Notes")
    st.write("Jot down quick ideas, instructions, or thoughts that aren't necessarily actionable tasks.")
    
    with st.form("note_form", clear_on_submit=True):
        note_title = st.text_input("Note Title", placeholder="e.g., Project Links / App Ideas")
        note_content = st.text_area("Write your thoughts here...")
        
        submit_note = st.form_submit_button("Save Note")
        if submit_note and note_content:
            st.session_state.notes.append({
                "title": note_title if note_title else "Untitled Note",
                "content": note_content,
                "time": datetime.datetime.now().strftime("%I:%M %p, %b %d")
            })
            st.toast("Note captured!", icon="💾")
            st.rerun()
            
    # --- DISPLAY SAVED NOTES ---
    st.markdown("---")
    st.subheader("📂 Saved Notes")
    
    if not st.session_state.notes:
        st.caption("No notes saved yet. Use the form above to add one.")
    else:
        # Display notes in reverse order (newest first)
        for i, note in enumerate(reversed(st.session_state.notes)):
            with st.expander(f"📌 {note['title']} ({note['time']})"):
                st.write(note['content'])