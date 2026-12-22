from datetime import date
import sqlite3
import pandas as pd
import streamlit as st

from database import get_connection, init_db


CATEGORIES = ["Electrical", "Plumbing", "Maintenance"]
STATUS_OPTIONS = ["Pending", "In Progress", "Resolved"]


def register_student(usn: str, name: str, room_number: str, contact: str) -> tuple[bool, str]:
    """Insert a new student record into the students table."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO students (usn, name, room_number, contact)
            VALUES (?, ?, ?, ?)
            """,
            (usn, name, room_number, contact),
        )
        conn.commit()
        return True, f"Student '{name}' ({usn}) registered successfully."
    except sqlite3.IntegrityError:
        return False, f"A student with USN '{usn}' is already registered."
    except sqlite3.Error as e:
        return False, f"Database error while registering student: {e}"
    finally:
        if conn:
            conn.close()


def get_all_students() -> list[sqlite3.Row]:
    """Fetch all registered students ordered by name."""
    conn = None
    try:
        conn = get_connection()
        rows = conn.execute(
            "SELECT student_id, usn, name, room_number, contact FROM students ORDER BY name ASC"
        ).fetchall()
        return rows
    except sqlite3.Error as e:
        st.error(f"Error loading students: {e}")
        return []
    finally:
        if conn:
            conn.close()


def submit_complaint(student_id: int, category: str, description: str) -> tuple[bool, str]:
    """Insert a new complaint with today's date and Pending status."""
    conn = None
    try:
        conn = get_connection()
        today_str = date.today().isoformat()
        conn.execute(
            """
            INSERT INTO complaints (student_id, category, description, complaint_date, status, resolution_note)
            VALUES (?, ?, ?, ?, 'Pending', '')
            """,
            (student_id, category, description, today_str),
        )
        conn.commit()
        return True, "Complaint submitted successfully with status 'Pending'."
    except sqlite3.Error as e:
        return False, f"Database error while submitting complaint: {e}"
    finally:
        if conn:
            conn.close()


def get_complaints(
    status_filter: str | None = None,
    category_filter: str | None = None,
    search_query: str | None = None,
) -> pd.DataFrame:
    """Fetch complaints joined with student details, with optional search and filters."""
    conn = None
    try:
        conn = get_connection()
        base_query = """
            SELECT
                c.complaint_id AS "Complaint ID",
                s.name AS "Student Name",
                s.usn AS "USN",
                s.room_number AS "Room Number",
                c.category AS "Category",
                c.description AS "Description",
                c.complaint_date AS "Complaint Date",
                c.status AS "Status",
                COALESCE(c.resolution_note, '') AS "Resolution Note"
            FROM complaints c
            JOIN students s ON c.student_id = s.student_id
        """
        conditions = []
        params: list[object] = []

        if status_filter and status_filter != "All":
            conditions.append("c.status = ?")
            params.append(status_filter)

        if category_filter and category_filter != "All":
            conditions.append("c.category = ?")
            params.append(category_filter)

        if search_query and search_query.strip():
            term = search_query.strip()
            like_term = f"%{term}%"
            if term.isdigit():
                conditions.append(
                    "(c.complaint_id = ? OR LOWER(s.usn) LIKE LOWER(?) OR LOWER(s.name) LIKE LOWER(?))"
                )
                params.extend([int(term), like_term, like_term])
            else:
                conditions.append("(LOWER(s.usn) LIKE LOWER(?) OR LOWER(s.name) LIKE LOWER(?))")
                params.extend([like_term, like_term])

        if conditions:
            base_query += " WHERE " + " AND ".join(conditions)

        rows = conn.execute(base_query + " ORDER BY c.complaint_id DESC", params).fetchall()

        if not rows:
            return pd.DataFrame(
                columns=[
                    "Complaint ID",
                    "Student Name",
                    "USN",
                    "Room Number",
                    "Category",
                    "Description",
                    "Complaint Date",
                    "Status",
                    "Resolution Note",
                ]
            )
        return pd.DataFrame([dict(row) for row in rows])
    except sqlite3.Error as e:
        st.error(f"Error loading complaints: {e}")
        return pd.DataFrame()
    finally:
        if conn:
            conn.close()


def get_complaint_counts() -> dict[str, int]:
    """Return total, pending, in-progress, and resolved complaint counts."""
    counts = {"Total": 0, "Pending": 0, "In Progress": 0, "Resolved": 0}
    conn = None
    try:
        conn = get_connection()
        rows = conn.execute(
            "SELECT status, COUNT(*) AS cnt FROM complaints GROUP BY status"
        ).fetchall()
        for row in rows:
            status = row["status"]
            cnt = row["cnt"]
            counts["Total"] += cnt
            if status in counts:
                counts[status] = cnt
        return counts
    except sqlite3.Error as e:
        st.error(f"Error loading dashboard counts: {e}")
        return counts
    finally:
        if conn:
            conn.close()


def update_complaint_status(complaint_id: int, status: str, resolution_note: str) -> tuple[bool, str]:
    """Update status and resolution note for a given complaint."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.execute(
            """
            UPDATE complaints
            SET status = ?, resolution_note = ?
            WHERE complaint_id = ?
            """,
            (status, resolution_note, complaint_id),
        )
        conn.commit()
        if cursor.rowcount == 0:
            return False, f"Complaint ID {complaint_id} was not found."
        return True, f"Complaint #{complaint_id} updated to '{status}'."
    except sqlite3.Error as e:
        return False, f"Database error while updating complaint: {e}"
    finally:
        if conn:
            conn.close()


def render_student_registration():
    st.header("Student Registration")
    st.write("Register a hostel student before submitting complaints.")

    with st.form("student_registration_form", clear_on_submit=True):
        usn = st.text_input("USN", placeholder="e.g., 1MS23CS001")
        name = st.text_input("Student Name", placeholder="e.g., Rahul Sharma")
        room_number = st.text_input("Room Number", placeholder="e.g., B-204")
        contact = st.text_input("Contact Number", placeholder="e.g., 9876543210")
        submitted = st.form_submit_button("Register Student")

        if submitted:
            clean_usn = usn.strip().upper()
            clean_name = name.strip()
            clean_room = room_number.strip().upper()
            clean_contact = contact.strip()

            if not clean_usn or not clean_name or not clean_room or not clean_contact:
                st.error("All fields (USN, Student Name, Room Number, Contact Number) are required.")
            elif not clean_contact.isdigit() or len(clean_contact) < 10:
                st.error("Please enter a valid contact number (at least 10 digits).")
            else:
                ok, msg = register_student(clean_usn, clean_name, clean_room, clean_contact)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)

    students = get_all_students()
    if students:
        st.subheader("Registered Students")
        df_students = pd.DataFrame([dict(s) for s in students])
        df_students.columns = ["Student ID", "USN", "Name", "Room Number", "Contact"]
        st.dataframe(df_students, width="stretch", hide_index=True)


def render_submit_complaint():
    st.header("Submit Complaint")
    st.write("Log a new hostel maintenance complaint.")

    students = get_all_students()
    if not students:
        st.warning("No students are registered yet. Please register a student first.")
        return

    student_map = {
        f"{s['usn']} - {s['name']} (Room {s['room_number']})": s["student_id"]
        for s in students
    }

    with st.form("submit_complaint_form", clear_on_submit=True):
        selected_label = st.selectbox("Select Registered Student", list(student_map.keys()))
        category = st.selectbox("Complaint Category", CATEGORIES)
        description = st.text_area(
            "Complaint Description",
            placeholder="Describe the issue clearly (e.g., Ceiling fan not working in room B-204).",
        )
        submitted = st.form_submit_button("Submit Complaint")

        if submitted:
            clean_desc = description.strip()
            if not clean_desc:
                st.error("Please enter a complaint description.")
            else:
                student_id = student_map[selected_label]
                ok, msg = submit_complaint(student_id, category, clean_desc)
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)


def render_complaint_table(
    status_filter: str | None,
    empty_message: str,
    category_filter: str | None = None,
    search_query: str | None = None,
):
    """Fetch and render a complaints table for the given search and filter options."""
    df = get_complaints(
        status_filter=status_filter,
        category_filter=category_filter,
        search_query=search_query,
    )
    if df.empty:
        st.info(empty_message)
    else:
        st.dataframe(df, width="stretch", hide_index=True)


def render_view_complaints():
    st.header("View Complaints")
    st.write("Search, filter, and browse submitted complaints.")

    tab_all, tab_pending, tab_resolved = st.tabs(
        ["All Complaints", "Pending Complaints", "Resolved Complaints"]
    )

    with tab_all:
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            search_query = st.text_input(
                "Search Complaints",
                placeholder="Search by Student USN, Student Name, or Complaint ID",
            )
        with col2:
            category_filter = st.selectbox("Filter by Category", ["All"] + CATEGORIES)
        with col3:
            status_filter = st.selectbox("Filter by Status", ["All"] + STATUS_OPTIONS)

        render_complaint_table(
            status_filter=status_filter,
            category_filter=category_filter,
            search_query=search_query,
            empty_message="No complaints match your search or filter criteria.",
        )

    with tab_pending:
        render_complaint_table("Pending", "No pending complaints found.")

    with tab_resolved:
        render_complaint_table("Resolved", "No resolved complaints found.")


def render_warden_dashboard():
    st.header("Warden Dashboard")
    st.write("Monitor complaint statistics and update complaint statuses.")

    counts = get_complaint_counts()
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Complaints", counts["Total"])
    col2.metric("Pending", counts["Pending"])
    col3.metric("In Progress", counts["In Progress"])
    col4.metric("Resolved", counts["Resolved"])

    st.divider()
    st.subheader("Update Complaint Status")

    if "warden_update_msg" in st.session_state:
        st.success(st.session_state.pop("warden_update_msg"))

    df_all = get_complaints()
    if df_all.empty:
        st.info("No complaints available to update.")
        return

    complaint_options = {
        f"#{row['Complaint ID']} | {row['Student Name']} ({row['USN']}) - {row['Category']} [{row['Status']}]": row
        for _, row in df_all.iterrows()
    }

    selected_key = st.selectbox("Select Complaint", list(complaint_options.keys()))
    selected_row = complaint_options[selected_key]
    complaint_id = int(selected_row["Complaint ID"])
    current_status = selected_row["Status"]
    status_index = STATUS_OPTIONS.index(current_status) if current_status in STATUS_OPTIONS else 0

    with st.form("update_status_form"):
        st.write(f"**Description:** {selected_row['Description']}")
        st.write(
            f"**Room:** {selected_row['Room Number']} | **Date:** {selected_row['Complaint Date']}"
        )
        new_status = st.selectbox(
            "New Status",
            STATUS_OPTIONS,
            index=status_index,
            key=f"status_{complaint_id}",
        )
        resolution_note = st.text_area(
            "Resolution Note",
            value=selected_row["Resolution Note"],
            placeholder="Enter action taken or remarks for the student...",
            key=f"note_{complaint_id}",
        )
        updated = st.form_submit_button("Update Status")

        if updated:
            ok, msg = update_complaint_status(
                complaint_id,
                new_status,
                resolution_note.strip(),
            )
            if ok:
                st.session_state["warden_update_msg"] = msg
                st.rerun()
            else:
                st.error(msg)

    st.divider()
    st.subheader("Pending vs. Resolved Complaints")
    tab_pending, tab_resolved = st.tabs(["Pending Complaints", "Resolved Complaints"])

    with tab_pending:
        render_complaint_table("Pending", "No pending complaints.")

    with tab_resolved:
        render_complaint_table("Resolved", "No resolved complaints.")


def main():
    st.set_page_config(
        page_title="Hostel Complaint Management System",
        page_icon="🏢",
        layout="wide",
    )
    init_db()

    st.sidebar.title("Hostel Complaint System")
    page = st.sidebar.radio(
        "Navigation",
        [
            "Student Registration",
            "Submit Complaint",
            "View Complaints",
            "Warden Dashboard",
        ],
    )

    if page == "Student Registration":
        render_student_registration()
    elif page == "Submit Complaint":
        render_submit_complaint()
    elif page == "View Complaints":
        render_view_complaints()
    elif page == "Warden Dashboard":
        render_warden_dashboard()


if __name__ == "__main__":
    main()
