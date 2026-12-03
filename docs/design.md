# REgistro - Design Document

**University Course Registration System**  
**Course:** CP317B Software Engineering, Fall 2026  
**Group:** 7  
**Team:** Ali Noormohammadi, Oneel Jaba, Milap Devang Shah  
**Product Owner:** Ali Noormohammadi  
**Updated:** December 2, 2026  
**Status:** Integrated prototype through Sprint 03.  
**Repository:** [CP317B-Project-Group7](https://github.com/noor5184/CP317B-Project-Group7)

This document describes the current REgistro implementation, its registration policies, and the verification performed on the integrated prototype. The Excel product backlog records story priorities, assignments, estimates, acceptance criteria, and statuses.

## 1. Project Concept

REgistro is a browser based university course registration system with student and administrator areas in one application. Its intended complete workflow allows students to browse course sections, check requirements and availability, register or withdraw, and view their schedules. Administrators maintain the academic information and student records needed for those workflows.

Sprint 01 established shared authentication, role permissions, profile ownership, and the management of terms, courses, sections, and student accounts. Sprints 02 and 03 added course search, academic requirements, cart registration, withdrawal, schedules, availability, and enrollment reporting.

The course project demonstrates one example institution. Academic terms, courses, sections, and student accounts are stored as editable data rather than being fixed in the page templates. The current schema does not include an institution table or support multiple institutions. Full multi university support remains a possible future extension.

## 2. Core Scope

### 2.1 Implemented in Sprint 01

- One Flask application with a persistent SQLite database.
- A shared login system that verifies password hashes and redirects users to the appropriate portal.
- Logout controls for both roles that clear the authenticated session.
- Server side administrator restrictions on management pages and submitted actions.
- A student portal that retrieves only the signed in student's linked profile.
- Administrator listings and creation/editing forms for academic terms, courses, sections, and student accounts.
- Section listings that can be filtered by academic term.
- Validation of required fields, duplicate identifiers, academic dates, section relationships, meeting days and times, capacities, and student account inputs.
- Transactions that keep linked user and student records consistent during account creation and editing.
- Fictional demonstration accounts for local development and testing.

### 2.2 Student Registration and Enrollment

- Students search for sections by term, course code, or name and review meeting times, available seats, and requirements.
- Administrators configure prerequisites and corequisites and record course completions.
- Students submit a term based cart. The application validates the selection and saves all enrollments together on success.
- Students view confirmed sections, section availability, and academic requirements. They can withdraw from eligible sections.
- Administrators review enrollment and remaining capacity by term.

### 2.3 Possible Future Extensions

Waitlists, tuition and payments, grades, transcripts, degree audits, multi university onboarding, automated notifications, a separate faculty role, and public hosting are outside the current committed prototype scope unless the group explicitly adds them to its plan.

## 3. Current Technical Design

### 3.1 Technology and Deployment

| Component | Current implementation |
|---|---|
| Application | One Python Flask application |
| Interface | HTML and CSS rendered with Jinja templates |
| Database | SQLite, accessed through Python's `sqlite3` module |
| Database location | `instance/registro.sqlite` |
| Authentication | Password hash verification and Flask sessions |
| Authorization | Server side role checks and session derived student identity |
| Demonstration environment | Browser connected to a local Flask development server |

The implementation uses SQL queries directly; it does not use an ORM. Public deployment is not part of the current local demonstration setup.

### 3.2 Module Responsibilities

| File or directory | Responsibility |
|---|---|
| `app.py` | Creates/configures Flask, establishes the instance paths and signing key, and registers database helpers and blueprints. |
| `auth.py` | Loads the signed in user, verifies credentials, handles portals/logout, checks roles and form tokens, and sets HTML cache control headers. |
| `db.py` | Opens/closes SQLite connections, enables foreign keys, and provides `init-db` and `seed-demo` commands. |
| `admin_terms.py` | Administrator term listing and creation/editing routes. |
| `admin_courses.py` | Administrator course listing and creation/editing routes. |
| `admin_sections.py` | Administrator section listing, term filtering, and creation/editing routes. |
| `admin_students.py` | Administrator student listing and account creation/editing routes. |
| `terms.py`, `courses.py`, `sections.py`, `students.py` | Record lookup/listing, input validation, and database creation/update operations for each record type. |
| `schema/schema.sql` | Defines the eight application tables and database constraints. |
| `templates/` | Login, portals, management lists, forms, and the shared management layout. |
| `static/site.css` | Styles pages that use the shared layout. |

Routes enforce permissions, read request values, call the data functions, and render feedback or redirect after a successful save. Data functions perform validation and parameterized SQL operations. Templates display the values and messages supplied by the routes.

The page templates extend `base.html`, which loads `static/site.css` and provides shared navigation, feedback messages, and logout. Each dashboard links to the actions available to its role.

### 3.3 Routes and Request Handling

| Route | Methods | Purpose |
|---|---|---|
| `/` | GET | Redirect to login or the signed in user's portal. |
| `/login` | GET, POST | Display the login form and verify credentials. |
| `/logout` | POST | Clear the session and redirect to login; a valid form token is required. |
| `/admin` | GET | Administrator dashboard. |
| `/student` | GET | Display the authenticated student's own profile. |

Administrator resources use these prefixes:

| Resource | Prefix |
|---|---|
| Academic terms | `/admin/terms` |
| Courses | `/admin/courses` |
| Sections | `/admin/sections` |
| Student accounts | `/admin/students` |

For each resource, `GET <prefix>/` opens its listing, while `<prefix>/new` and `<prefix>/<id>/edit` support GET and POST for creation and editing. All these routes require the administrator role. The edit identifier refers to that resource's record; student management URLs use `students.id`, not `users.id`.

The section listing accepts an optional `term_id` query parameter. An empty value lists all sections; a valid positive integer filters by term. Invalid numeric input returns HTTP 400. An unknown but valid numeric term ID produces an empty listing.

With a valid form token where required, unauthenticated requests to protected routes redirect to login and requests from the wrong role receive HTTP 403. Missing records requested through authorized edit routes return HTTP 404. Invalid or missing POST form tokens return HTTP 400 before the route runs.

Student routes cover course search, cart submission, personal schedules, withdrawal, availability, and registration requirements. Administrator routes also support course completions, requirement management, and enrollment reporting. The [Useful Pages table](../README.md#useful-pages) lists the user facing routes.

### 3.4 Persistence and Local Setup

`init-db` reads `schema/schema.sql` and creates missing tables. The schema uses `CREATE TABLE IF NOT EXISTS`; this command does not provide migrations for changing the structure of existing tables.

`seed-demo` creates one fictional administrator and two fictional student accounts, including their linked student profiles. Existing usernames are left unchanged. It does not create academic terms, courses, or sections. Those records must be created locally through the management forms or development data functions. A fresh database can therefore have working logins but an empty academic term dropdown until a term is created.

Each developer's database is local. Git distributes the application and schema, not saved demonstration records. The database and persistent signing key are stored in the ignored `instance/` directory. `.venv/` and `__pycache__/` are also ignored. Installation and run commands belong in the README.

### 3.5 Validation and Saved Changes

| Record type | Current server side checks |
|---|---|
| Academic term | Nonblank code/name; valid dates; end date not earlier than start; unique code. |
| Course | Nonblank code/title; unique code; optional description. |
| Section | Existing course/term; nonblank code/location; at least one valid meeting day; valid times with end later than start; non negative whole number capacity within SQLite's signed integer range; unique code within its course and term. |
| Student account | Nonblank identity fields; unique username/student number; username 3-50 ASCII letters, digits, dots, underscores, or hyphens; student number 3-30 ASCII letters, digits, or hyphens; full name at most 120 characters. |
| Student password | Required for creation; at least eight characters when supplied; cannot consist only of spaces. An empty password during editing preserves the existing hash. |

Identifier/name fields handled by these validators are trimmed. Passwords are not trimmed before hashing. Browser controls provide additional input guidance, while backend checks remain responsible for accepting or rejecting saved values.

Invalid input is displayed as a validation error. Successful saves are committed and redirect to the saved record's edit page with a confirmation message. User and student inserts/updates share one transaction: if the linked profile operation fails, changes to the login record, including a replacement password hash, are rolled back too.

## 4. Users

### 4.1 Student

Students view their own profile, search available sections, review requirements, build a cart, and submit it for registration. They can view confirmed sections and withdraw where allowed. The application uses the student linked to the signed in account for profile, schedule, registration, and withdrawal actions.

### 4.2 Administrator

Currently, an administrator can list, create, and edit academic terms, courses, sections, and student accounts. Student account editing supports identity changes and optional password replacement. These forms do not create administrator accounts or change a student's role.

Administrators also maintain course completions and prerequisite and corequisite rules. The enrollment report shows section capacity, enrollment, and remaining seats by term. A section's capacity cannot be reduced below its current enrollment.

### 4.3 Additional Roles

A separate faculty/professor role is not implemented. The prototype uses the two roles permitted by the current schema: `student` and `admin`.

## 5. Data Model

### 5.1 Implemented Tables

| Table | Stored columns |
|---|---|
| `users` | `id`, `username`, `password_hash`, `role` |
| `students` | `id`, `user_id`, `student_number`, `full_name` |
| `terms` | `id`, `code`, `name`, `start_date`, `end_date` |
| `courses` | `id`, `code`, `title`, `description` |
| `sections` | `id`, `course_id`, `term_id`, `code`, `meeting_days`, `start_time`, `end_time`, `location`, `capacity` |
| `course_completions` | `id`, `student_id`, `course_id`, `completed_on` |
| `enrollments` | `id`, `student_id`, `section_id`, `registered_at` |
| `course_requirements` | `id`, `course_id`, `required_course_id`, `requirement_type` |

Every table has an integer primary key named `id`. Usernames, term codes, and course codes have case insensitive uniqueness. Section code uniqueness is case insensitive within the same course and term. Student numbers are unique under the current schema's default text comparison.

The main relationships are:

- `students.user_id` references `users.id` and is unique. Each student profile belongs to one login account, and one account can have at most one student profile. Normal student creation inserts both records together; administrator accounts have no student profile.
- `sections.course_id` references `courses.id`. A course can have multiple sections.
- `sections.term_id` references `terms.id`. A term can contain multiple sections.
- `(course_id, term_id, code)` is unique. The same section code can be reused for a different course or term.

Database checks restrict roles to `student` or `admin`, require term end dates not to precede start dates, require section end times to follow start times, and require capacity to be a non negative integer. SQLite foreign key enforcement is enabled for application connections. Backend validation adds checks such as accepted meeting days and the existence of selected related records.

Student profile IDs and login IDs are separate identifiers. Authentication uses `users.id`; the student portal locates its profile through `students.user_id`. This distinction prevents account lookup from depending on an assumed equality between the two primary keys.

### 5.2 Cart and Enrollment State

The Flask session stores selected section IDs by term. Confirmed registrations are stored in `enrollments`. Schedules, availability, and reports read the saved enrollments, so a cart selection does not reserve a seat. A successful withdrawal deletes its enrollment row and releases the seat.

A completion links a student to a completed course. A requirement links a course to another course and applies in the direction recorded. Configure both directions when each course must require the other.

## 6. Main User Flows

### 6.1 Login and Own Profile - Implemented

1. The user opens the login form and submits credentials with a valid form token.
2. The server looks up the username and verifies the submitted password against its hash.
3. A successful login clears the prior session, stores the authenticated user ID, and redirects according to the database role.
4. An administrator receives the management dashboard. A student receives the profile linked to their authenticated user ID.
5. Invalid credentials display an error without authenticating the user.

### 6.2 Logout - Implemented

1. The user submits the logout form from their portal or shared navigation.
2. The server validates the form token, clears the session, and redirects to login.
3. Later requests to protected pages require authentication again.

### 6.3 Academic Term, Course, and Section Management - Implemented

1. The administrator opens the appropriate management listing from the dashboard/navigation.
2. They select Add or Edit and submit the required values.
3. For a section, they select an existing course and term and provide its meeting details, location, and capacity.
4. The server checks permissions, the form token, field validity, duplicate identifiers, and required relationships.
5. A valid save is committed and opens the edit page with confirmation. Invalid input displays feedback without saving the rejected change.
6. The administrator can return to listings and filter sections by academic term.

### 6.4 Student Account Management - Implemented

1. The administrator opens the student listing and selects Add or Edit.
2. Creation requires a username, password, student number, and full name. Editing permits a blank password to keep the existing credential.
3. The server validates the submitted fields and creates or updates the linked login and student records in one transaction.
4. A duplicate or other rejected linked change rolls back the transaction and displays an error.
5. A successful save opens the edit page with confirmation. The account can authenticate using its saved credentials, and its portal displays the linked profile.

### 6.5 Student Registration

1. The student searches for sections and reviews meetings, seats, and requirements.
2. **Add** places an eligible section in the term's cart. Full sections, duplicate courses, and timetable conflicts prevent selection.
3. **Submit registration** rechecks seats, duplicates, and conflicts, then checks academic eligibility. A prerequisite requires a completion record. A corequisite must be in the same submission.
4. The application saves the entire selection in one SQLite write transaction, clears the cart, and shows the registered sections. If submission fails, the application explains why and saves no new enrollments.

### 6.6 Student Withdrawal and Reporting

On **My Schedule**, a student confirms withdrawal from one of their enrolled sections. The application checks ownership and blocks withdrawal if another course the student is keeping requires the section's course as a corequisite. A successful withdrawal releases the seat. The schedule, availability page, and administrator report reflect the saved enrollment records.

## 7. Product Backlog and Sprint Alignment

Sprint 01 selected six high priority stories totaling **20 story points**:

| Story ID | Title | Points | Current implementation |
|---|---|---:|---|
| AUTH-1 | User Login | 5 | Credentials, password verification, sessions, and portal redirection implemented. |
| AUTH-2 | User Logout | 1 | Logout and subsequent protected access restrictions implemented. |
| AUTH-3 | Role Based Access | 3 | Current page/action permissions and student profile ownership implemented. |
| ADM-4 | Manage Academic Terms | 3 | Term listings, creation/editing, validation, and persistence implemented. |
| ADM-1 | Manage Course Offerings | 5 | Course/section forms, listings, navigation, term filtering, and persistence implemented. |
| ADM-3 | Manage Student Records | 3 | Student account creation/editing, validation, linked transactions, and persistence implemented. |

The following workflows were added in Sprints 02 and 03. The sprint reports and Excel backlog record story acceptance.

| Sprint | Stories |
|---|---|
| Sprint 02 | UI-1 Course Search; REG-1 Course Registration; ADM-2 Manage Registration Requirements; ADM-5 Maintain Course Completion Records. |
| Sprint 03 | REG-2 Course Withdrawal; UI-2 View Schedule; UI-3 View Course Availability; REP-1 Enrollment Report; UI-4 View Registration Requirements; UI-5 Accessible Forms and Navigation. |

The Excel backlog governs any subsequent changes to this plan. Its task level statuses and the Sprint 01 report should reflect actual completed work and acceptance evidence.

## 8. Ethical, Security, and Quality Considerations

### 8.1 Student Privacy and Role Permissions

Demonstrations use fictional student information. Administrator routes check the authenticated user's role on the server, including submitted actions. Hiding a navigation link is supplementary to these checks.

The student portal queries the profile associated with the signed in `users.id`; query parameters cannot select another student's profile. A student account without a linked profile is rejected with HTTP 403. Schedule, registration, and withdrawal use the student linked to the authenticated account.

### 8.2 Account and Request Security

- Passwords are stored as hashes using Werkzeug's password helpers and verified against those hashes at login.
- Student lookup/listing functions do not return password hashes to management templates. Password fields are not repopulated with submitted passwords after validation errors.
- Flask sessions carry the authenticated user ID. The application reloads the current user and role from the database on each request; a missing user clears the session.
- Successful login clears the prior session, and logout clears the authenticated session. The configured session cookie uses `SameSite=Lax`.
- POST requests require a session matching form token, including login, logout, and administrator saves.
- A generated signing key is persisted under `instance/` and excluded from Git with the database.
- Parameterized SQL is used for record values.
- HTML responses use `Cache-Control: no-store`.

These describe the local prototype's implemented controls, not a completed production security assessment.

### 8.3 Correctness and Fairness

Registration checks enrollment and capacity in a SQLite write transaction and commits all enrollments together. Capacity edits and withdrawals also check the saved enrollment before updating it.

### 8.4 Usability and Accessibility

Current pages provide labelled controls, required field guidance, text feedback, empty list messages, and administrator navigation. Some templates use status/alert roles for messages. These are useful foundations, but a complete keyboard, focus, contrast, and error feedback review has not been established as complete. UI-5 reserves the final accessibility review and fixes; accessibility should also be considered during ongoing development.

## 9. Future Work

Potential extensions include coordinated withdrawal from linked sections, withdrawal history, multi institution support, and public deployment.

## 10. Development Progress and Verification

### 10.1 Current Progress

The application foundation, authentication, administrator management screens, data operations, and dashboard/listing navigation are implemented. Integration resolved missing course/section listing endpoints, connected the term/student blueprints and student update logic, and placed the stylesheet in Flask's static directory.

Development verification has used manual browser checks, Flask shell queries, and request level checks with Flask's test client. Checks have covered authentication/logout, saved records, validation, linked account rollback, and management navigation. Ali's final permissions and current profile ownership checks passed.

### 10.2 Verified Access and Ownership Behaviour

| Check | Recorded development result |
|---|---|
| Administrator dashboard, listings, creation pages, and existing edit pages | Authorized pages open. |
| Student direct requests to administrator pages | HTTP 403. |
| Logged out requests to protected pages | Redirect to login. |
| Student POSTs to four creation and four existing record edit endpoints, using valid form tokens | All eight rejected with HTTP 403. |
| Logged out POSTs to the same eight endpoints, using valid form tokens | All eight redirected to login. |
| Database dump before/after those denied POSTs | Unchanged. |
| Separate sessions for the two demonstration students | Each displays its own profile. |
| Attempts to request the other student's identity through profile query parameters | The signed in student's own profile remains displayed. |

The denied POST checks tested the role guard before record processing; they were not a substitute for valid input acceptance tests of administrator saves. The profile checks in this subsection cover the student portal. The integrated registration checks are recorded below.

### 10.3 Registration and Layout Checks

See [development verification](testing.md) for the integrated registration, withdrawal, reporting, and shared layout checks. The sprint reports and product backlog contain the team's acceptance evidence.

## 11. Current Decisions

- One Python Flask web application serves both student and administrator areas.
- One shared authentication system and SQLite database support the prototype.
- Jinja templates provide the browser interface with shared navigation for both roles.
- The demonstration uses one example institution and fictional accounts/academic data; no multi institution model is implemented.
- Students build a term based cart and submit required corequisites together.
- Administrators maintain course offerings, academic requirements, student accounts, and completion records and can view enrollment reports.
- Student account creation always assigns the student role. The current student management form does not manage administrator roles.
- Local demonstration is the current deployment target; public hosting is undecided.
- Ali Noormohammadi is Product Owner for Group 7.
- Existing FR/NFR identifiers are retained below. Backlog clarifications and implementation status are recorded separately from their requirement definitions.

## 12. Requirements Refinement and Implementation Status

The functional and non functional definitions below retain the existing requirement IDs, titles, and wording. They describe the intended system as a whole. Sections 12.3 and 12.4 identify current coverage and the additional clarifications in the Milestone 02 backlog.

### 12.1 Functional Requirements

#### FR-01: User Authentication

The system shall allow students and administrators to securely sign in using their account credentials. The system shall identify the user's role and direct them to the appropriate student or administrator area.

#### FR-02: Course Search and Browsing

The system shall allow students to search and browse available course sections for an academic term. Students shall be able to view relevant course and section information.

#### FR-03: View Course Availability

The system shall display section capacity, enrollment information, and the number of remaining seats so that students can determine whether space is available before attempting registration.

#### FR-04: Course Registration

The system shall allow a student to register for an available course section. Before completing registration, the system shall check the student's identity, existing enrollment, prerequisites, and remaining capacity.

#### FR-05: Registration Rule Validation

The system shall prevent enrollment when a section is full, when the student already has an active enrollment in that section, or when required prerequisites have not been satisfied. If registration fails, the system shall display a clear reason.

#### FR-06: Course Withdrawal

The system shall allow students to withdraw from a section in which they are currently enrolled. After withdrawal, the system shall update the student's enrollment record and make the released seat available again.

#### FR-07: View Student Schedule

The system shall allow students to view their registered course sections and associated meeting times in a personal schedule.

#### FR-08: Manage Course Offerings

The system shall allow administrators to create and modify academic terms, courses, sections, section capacities, and course prerequisites.

#### FR-09: Manage Student Records

The system shall allow authorized administrators to create and maintain student account and record information required for course registration.

#### FR-10: Enrollment Reporting

The system shall allow administrators to view enrollment counts and remaining seats for course sections so that registration levels can be monitored.

### 12.2 Non-Functional Requirements

#### NFR-01: Security

The system shall use authenticated sessions and role based access control. Students shall not be able to access administrator functions by manually entering administrator URLs. Passwords should be stored as hashes rather than plaintext.

#### NFR-02: Privacy

Students shall only be able to access their own schedules and enrollment information. Private student information shall only be accessible to authorized users, and demonstration data should use fictional student information.

#### NFR-03: Usability

The application shall provide clear and understandable student and administrator interfaces. Registration failures and other errors should explain what went wrong so that users understand the action required.

#### NFR-04: Accessibility

Forms and controls should use clear labels, support keyboard navigation, maintain readable visual contrast, and communicate errors without relying only on colour.

#### NFR-05: Data Integrity and Correctness

The system shall maintain consistent enrollment and capacity information. Registration and seat assignment should occur together so that two registration requests cannot both claim the final available seat.

### 12.3 Current Coverage

| Requirement | Integrated implementation |
|---|---|
| FR-01 User Authentication | Shared sign in and logout with separate dashboards by role. |
| FR-02 Course Search and Browsing | Search sections by term, course code, or title. |
| FR-03 View Course Availability | Show available seats based on saved enrollments. |
| FR-04 Course Registration | Select sections by term, submit the cart, and view confirmed registrations. |
| FR-05 Registration Rule Validation | Validate capacity, duplicates, timetable conflicts, prerequisites, and corequisites. |
| FR-06 Course Withdrawal | Withdraw from an owned enrollment when the remaining schedule permits it. |
| FR-07 View Student Schedule | View confirmed sections and meeting times in My Schedule. |
| FR-08 Manage Course Offerings | Manage terms, courses, sections, capacity, and academic requirements. |
| FR-09 Manage Student Records | Manage student accounts and course completion records. |
| FR-10 Enrollment Reporting | View enrollment and remaining seats by term. |
| NFR-01 Security | Hashed passwords, authenticated sessions, role checks, and POST form tokens. |
| NFR-02 Privacy | Student actions use the authenticated identity, and demo data is fictional. |
| NFR-03 Usability | Shared navigation, cart feedback, and descriptive registration errors. |
| NFR-04 Accessibility | Labelled controls, visible focus styling, and text feedback. |
| NFR-05 Data Integrity and Correctness | Foreign keys, uniqueness constraints, and transactional enrollment and withdrawal. |

### 12.4 Implemented Backlog Clarifications

A prerequisite uses a recorded completion. A corequisite must be in the same cart submission as the dependent course. Duplicate enrollment checks apply across sections of the same course in the same term. Withdrawal is blocked when another enrolled course still requires the course being dropped as a corequisite.
