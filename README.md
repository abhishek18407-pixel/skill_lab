# Hostel Complaint Management System

A web-based **Hostel Complaint Management System** built with **Python**, **Streamlit**, and **SQLite**. It enables hostel students to register and submit maintenance complaints, and allows the hostel warden to track, filter, and update complaint statuses.

---

## Technology Stack

- **Language:** Python 3.12
- **Frontend / UI:** Streamlit
- **Database:** SQLite (`hostel_complaints.db`)
- **Environment:** Python Virtual Environment (`venv`)
- **IDE:** Visual Studio Code (VS Code)
- **Version Control:** Git & GitHub

---

## Features

1. **Student Registration**
   - Register students with USN, Name, Room Number, and Contact Number.
   - Validates input fields and prevents duplicate USN registrations.
2. **Submit Complaint**
   - Select a registered student and complaint category (`Electrical`, `Plumbing`, `Maintenance`).
   - Automatically records the complaint date and sets the initial status to `Pending`.
3. **View Complaints & Search/Filter**
   - View all submitted complaints joined with student details.
   - Separate tabs for **All Complaints**, **Pending Complaints**, and **Resolved Complaints**.
   - Search complaints by **Student USN**, **Student Name**, or **Complaint ID**, and combine with **Category** and **Status** filters.
4. **Warden Dashboard**
   - Displays live metric counts for **Total**, **Pending**, **In Progress**, and **Resolved** complaints.
   - Allows the warden to update complaint status (`Pending`, `In Progress`, `Resolved`) and add a resolution note.

---

## Database Structure

Database file: `hostel_complaints.db` (with SQLite foreign key support enabled via `PRAGMA foreign_keys = ON;`).

### `students` Table
| Column | Type | Constraints |
|--------|------|-------------|
| `student_id` | INTEGER | PRIMARY KEY AUTOINCREMENT |
| `usn` | TEXT | UNIQUE NOT NULL |
| `name` | TEXT | NOT NULL |
| `room_number` | TEXT | NOT NULL |
| `contact` | TEXT | NOT NULL |

### `complaints` Table
| Column | Type | Constraints |
|--------|------|-------------|
| `complaint_id` | INTEGER | PRIMARY KEY AUTOINCREMENT |
| `student_id` | INTEGER | NOT NULL, FOREIGN KEY (`students.student_id`) |
| `category` | TEXT | NOT NULL |
| `description` | TEXT | NOT NULL |
| `complaint_date` | TEXT | NOT NULL |
| `status` | TEXT | DEFAULT `'Pending'` |
| `resolution_note` | TEXT | NULLABLE |

---

## Installation Instructions

1. **Clone the repository:**
   ```bash
   git clone https://github.com/abhishek18407-pixel/hostel-complaint-management-system.git
   cd hostel-complaint-management-system
   ```

2. **Initialize the SQLite database (optional, auto-created on app startup):**
   ```bash
   python database.py
   ```

---

## Virtual Environment Setup

Create and activate a Python virtual environment in the project folder:

- **Windows (PowerShell in VS Code):**
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate.ps1
  ```

- **Windows (Command Prompt):**
  ```cmd
  python -m venv venv
  venv\Scripts\activate.bat
  ```

Install dependencies:
```powershell
pip install -r requirements.txt
```

---

## How to Run the Application

With the virtual environment activated, run:
```powershell
streamlit run app.py
```

Open your browser to `http://localhost:8501`.

---

## Screenshots

> Add screenshots of your running application here (e.g., inside a `screenshots/` folder):
> - `Student Registration`
> - `Submit Complaint`
> - `View Complaints (Search & Filter)`
> - `Warden Dashboard`

---

## AI Tools Used During Development

- **AI Coding Assistant (Antigravity / Gemini):** Used for structured requirement analysis, designing the SQLite schema in `database.py`, building and debugging the Streamlit UI in `app.py`, implementing parameterized SQL search/filtering, and setting up Git/GitHub documentation. All generated code and database operations were executed and verified locally.
