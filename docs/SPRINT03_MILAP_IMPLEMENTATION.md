# Sprint 03 – Milap Implementation Package

Implemented modules and templates in this working package:
- REG-2.2: withdrawal controls with confirmation and student-owned enrollment restriction (registration_views.py).
- UI-2.1: term-filtered personal schedule with meeting information and empty state.
- UI-3.1: seat counts derived from saved enrollments; full sections display zero.
- REP-1.2: admin-only term-specific enrollment report.
- UI-4.1: prerequisite/corequisite relationship display from shared relationship records.
- UI-5.1: new views use shared base template; dashboard links added.
- UI-5.3: labels, empty-state feedback, confirmation, and explicit full indicators included.

## Important integration note
The uploaded Sprint 2 package did not include a full course registration/requirements engine or the team's merged project. This implementation introduces `enrollments` and `course_requirements` tables and assumes that authentication decorators and the base template remain compatible. Existing `auth.py` session conventions should be verified in the team's actual merged checkout. The withdrawal code enforces student ownership and the simple direct corequisite relationship check; the broader transaction and policy behavior needs team-level validation.

## Verify locally
1. Merge the module and templates into the team's Flask project.
2. Run `flask --app app init-db`.
3. Check auth/session and CSRF/form-token conventions, add CSRF to the new POST route if the merged app uses it.
4. Sign in as student and test schedule, withdrawal, term filtering, and unauthorized access.
5. Sign in as administrator and test report and navigation.
6. Configure prerequisite/corequisite relationships through the existing admin requirement feature and verify display.
7. Check availability/report counts after registering or withdrawing.

No real browser session or merged team repository was available here; do not treat these integration checks as passed.
