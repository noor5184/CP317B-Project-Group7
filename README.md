# REgistro

**University Course Registration System**  
**CP317B Software Engineering - Group 7 - Fall 2026**

REgistro is a Flask and SQLite course registration application with student and administrator portals. Students can search for offered sections, build a selection for an academic term, and submit it for registration.

**Team:** Ali Noormohammadi, Oneel Jaba, Milap Devang Shah  
**Product Owner:** Ali Noormohammadi

## Current Features

- Students and administrators sign in through a shared login page and reach the dashboard for their role.
- Administrators manage academic terms, courses, sections, student accounts, course completions, and prerequisite and corequisite rules.
- Students search for sections by term, course code, or course name and see meeting details, available seats, and configured requirements.
- Students build a term-based registration cart. Submitting it checks seats, duplicate courses, timetable conflicts, and academic requirements before saving the selection. Prerequisites require a recorded completion, and corequisites must be in the same submission.
- Students can view their confirmed sections in My Schedule and withdraw when the section is eligible for withdrawal.
- Section Availability and the administrator Enrollment Report show capacity, enrollment counts, and remaining seats.

## Requirements

- Python 3.14. The project has been verified on Windows with Python 3.14.5.
- Git or GitHub Desktop to obtain the repository.
- A web browser.

Python dependencies are pinned in [requirements.txt](requirements.txt), including Flask 3.1.3. The application uses Python's `sqlite3` module for its local database.

## Setup and Run - Windows CMD

Run the commands from the repository root, which contains `app.py` and `requirements.txt`. The commands below use the environment's Python directly, so activating the environment is unnecessary.

### 1. Clone the repository

Clone with GitHub Desktop, or run:

```bat
git clone https://github.com/noor5184/CP317B-Project-Group7.git
cd CP317B-Project-Group7
```

If you already cloned the repository, open CMD in that existing project folder and continue with the next step.

### 2. Create the Python environment and install dependencies

```bat
py -3.14 -m venv .venv
```

```bat
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Initialize the database and create demonstration accounts

```bat
.\.venv\Scripts\python.exe -m flask --app app init-db
```

```bat
.\.venv\Scripts\python.exe -m flask --app app seed-demo
```

`init-db` reads `schema/schema.sql` and creates missing tables. `seed-demo` creates the fictional accounts listed below, leaving existing usernames unchanged.

**These commands do not create academic terms, courses, or sections.** A fresh database needs those records before a section can be saved; see the first-run walkthrough below.

### 4. Start the application

```bat
.\.venv\Scripts\python.exe -m flask --app app run --debug
```

Open **[http://127.0.0.1:5000](http://127.0.0.1:5000)** in your browser. Keep the terminal open while using the application. Press **Ctrl+C** in that terminal to stop the server.

This command runs the local development server for the prototype demonstration. On subsequent runs, use the same start command; recreating the environment and demonstration accounts is not required.

## Demonstration Accounts

The following credentials are created by `seed-demo` in a fresh database:

| Role | Username | Password | Student profile |
|---|---|---|---|
| Administrator | `admin` | `AdminDemo123!` | Not applicable |
| Student | `student1` | `StudentDemo123!` | Alex Cruz - TEST1001 |
| Student | `student2` | `StudentDemo123!` | Sam Rivera - TEST1002 |

These are fictional local demonstration accounts. If an existing account's details or password have been changed, running `seed-demo` again does not reset them.

## First-Run Walkthrough

Run `init-db` and `seed-demo` using the setup commands above, then start REgistro. Use a fresh local database to reproduce the walkthrough from the beginning.

### Create the demo records

1. Sign in as `admin`. Under **Manage academic terms**, add `DEMO2026` with the name `Demo Term`, start date `2026-09-01`, and end date `2026-12-31`.
2. Add the two courses under **Manage courses**. Under **Manage sections**, create one section for each course in `DEMO2026`.

| Course code | Course title | Section | Days | Time | Location | Capacity |
|---|---|---|---|---|---|---|
| `DEMO101` | Demo Programming | `01` | Mon, Wed | 09:00–09:50 | Demo Room 101 | 1 |
| `DEMO102` | Demo Programming Lab | `01` | Mon, Wed | 10:00–10:50 | Demo Room 102 | 1 |

3. Under **Manage registration requirements**, add a **Corequisite** with `DEMO101` as the course and `DEMO102` as the required course.

### Try registration

1. Sign in as `student1`. Open **Course search**, select `DEMO2026`, and click **Search**.
2. Add `DEMO101` by itself. Open **Selected courses** and click **Submit registration**. REgistro asks for `DEMO102` in the same submission, keeps `DEMO101` in the cart, and leaves **Registered courses** empty.
3. Return to **Course search** and add `DEMO102`. Submit the cart again. Both sections appear under **Registered courses** and the cart clears. Open **My Schedule** from the student dashboard to see both sections and their meeting times.
4. Sign in as `student2` and search the same term. Both sections display a full message and disable **Add**.

## Useful Pages

Use these paths after starting the application:

| Page | Path | Required role |
|---|---|---|
| Login | `/login` | None |
| Administrator dashboard | `/admin` | Administrator |
| Academic terms | `/admin/terms/` | Administrator |
| Courses | `/admin/courses/` | Administrator |
| Sections | `/admin/sections/` | Administrator |
| Student accounts | `/admin/students/` | Administrator |
| Own student profile | `/student` | Student |
| Course completions | `/admin/completions/` | Administrator |
| Registration requirements | `/admin/requirements/` | Administrator |
| Enrollment Report | `/admin/reports/enrollment` | Administrator |
| Course search | `/student/courses/` | Student |
| Selected and registered courses | `/student/registration/` | Student |
| My Schedule | `/student/schedule` | Student |
| Section Availability | `/student/availability` | Student |
| Registration Requirements | `/student/requirements` | Student |

The management listings provide Add and Edit links. Use the visible **Log out** button to end a session; logout is a POST action rather than a page to open through the address bar.

## Local Data and Git

- The application stores its database at `instance/registro.sqlite` and its persistent session-signing key at `instance/secret_key`.
- `instance/`, `.venv/`, and `__pycache__/` are excluded by `.gitignore`.
- Each developer has their own database. Pulling application changes does not copy another teammate's saved courses, terms, sections, or accounts.
- `init-db` creates missing tables without deleting existing records. It does not migrate the structure of existing tables.
- `seed-demo` creates missing demonstration accounts; it does not seed academic offerings or reset existing accounts.
- If moving to a new clone and retaining local records, copy the existing `instance/` folder while the application is stopped, and recreate the Python environment in its new location.

## Enrollment Helpers

These functions live in `enrollments.py` and run inside a Flask application context. For student actions, use the `students.id` linked to the signed-in account.

| Function | What it provides |
|---|---|
| `list_student_enrollments(student_id, term_id)` | Registered sections and meeting details for the student's selected term. |
| `get_section_remaining_seats(section_id)` | Available seats for a section, calculated from capacity and current enrollment. |
| `withdraw_from_section(student_id, term_id, section_id)` | Removes the enrollment and returns its course code. Raises `ValueError` if the student is unregistered for the section or the withdrawal would break a corequisite. |
| `list_enrollment_report(term_id)` | One row per section in the term, including empty sections, with course details, capacity, `enrollment_count`, and `remaining_seats`. |

The demo pair also exercises the withdrawal helper. With both courses registered, withdrawing from `DEMO102` is rejected because `DEMO101` requires it. Withdrawing from `DEMO101` succeeds and brings its remaining seats back to one.

## Project Structure

| File or directory | Purpose |
|---|---|
| `app.py` | Application configuration and blueprint registration. |
| `auth.py` | Login/logout, portals, role checks, form-token checks, and session-derived profile access. |
| `admin_*.py` | Administrator listing and creation/editing routes. |
| `student_courses.py`, `student_registration.py`, `registration_views.py` | Student search, cart, registration, schedule, withdrawal, availability, and requirements. |
| `enrollments.py`, `course_requirements.py`, `completions.py` | Enrollment transactions, academic eligibility checks, and completion records. |
| `courses.py`, `sections.py`, `terms.py`, `students.py` | Validation and database operations for their record types. |
| `db.py` | SQLite connections and the database/demo initialization commands. |
| `schema/schema.sql` | Definitions and constraints for the eight application tables. |
| `templates/` | Jinja pages and the shared management layout. |
| `static/site.css` | Styles used by the shared layout. |
| `requirements.txt` | Pinned Python dependencies. |
| `docs/design.md` | Current design, data model, requirements, verification summary, and planned work. |

## Verification and Troubleshooting

Development checks cover sign-in, management forms, cart validation, confirmed registration, withdrawal, and seat counts. See [development verification](docs/testing.md) for the checks performed. The sprint reports and Excel backlog record formal story acceptance.

| Symptom | Check or action |
|---|---|
| `ModuleNotFoundError: No module named 'flask'` | Use the `.venv` Python commands above and install `requirements.txt` into that environment. |
| SQLite reports `no such table` | Run `init-db`, then `seed-demo` where needed, using the same checkout and environment as the application. |
| The academic term or course dropdown is empty | Create the missing term/course through its management page. The demonstration-account command does not create these records. |
| A management page reports `BuildError` for `admin_courses.course_list` or `admin_sections.section_list` | Confirm the checkout includes the integrated listing routes, restart the server, and ensure it is running from the updated project folder. Reinitializing the database does not create missing Flask endpoints. |
| A form reports that it expired | Reload the form and submit it again from the current signed-in browser session. |
| Old demonstration records are absent after cloning | Check which project's `instance/registro.sqlite` is being used. Local database contents are not transferred through Git. |

## Future Work

The prototype demonstrates one institution on a local server. Future work could preserve withdrawal history and let students withdraw from linked sections together when registration policy permits it. Other possible extensions include waitlists, payments, grades and transcripts, multi-institution support, and public hosting.

See [docs/design.md](docs/design.md) for the system design and requirements coverage. The Excel product backlog records story priorities, assignments, acceptance criteria, and statuses.
