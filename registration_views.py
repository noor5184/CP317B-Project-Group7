"""Sprint 03 student schedule, withdrawal controls, seats, requirements."""
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from auth import role_required
from db import get_db
from enrollments import withdraw_from_section

bp=Blueprint('registration_views',__name__,url_prefix='/student')
def _student_id():
 from flask import session
 row=get_db().execute("SELECT id FROM students WHERE user_id=?",(session.get('user_id'),)).fetchone()
 if not row:abort(403)
 return row['id']
def _sections(term_id=None):
 sql="""SELECT sec.id section_id,sec.code section_code,sec.meeting_days,sec.start_time,sec.end_time,sec.location,sec.capacity,
 c.id course_id,c.code course_code,c.title,t.id term_id,t.name term_name,
 (SELECT COUNT(*) FROM enrollments e WHERE e.section_id=sec.id) enrolled,
 sec.capacity-(SELECT COUNT(*) FROM enrollments e WHERE e.section_id=sec.id) remaining
 FROM sections sec JOIN courses c ON c.id=sec.course_id JOIN terms t ON t.id=sec.term_id"""
 params=[]
 if term_id:sql+=' WHERE t.id=?';params=[term_id]
 return get_db().execute(sql+' ORDER BY t.start_date,c.code,sec.code',params).fetchall()
@bp.get('/schedule')
@role_required('student')
def schedule():
 terms=get_db().execute('SELECT id,name FROM terms ORDER BY start_date DESC').fetchall();term=request.args.get('term',type=int)
 rows=get_db().execute("""SELECT sec.id AS section_id,c.code course_code,c.title,sec.code section_code,sec.meeting_days,sec.start_time,sec.end_time,sec.location,t.id term_id,t.name term_name
 FROM enrollments e JOIN sections sec ON sec.id=e.section_id JOIN courses c ON c.id=sec.course_id JOIN terms t ON t.id=sec.term_id WHERE e.student_id=? AND (? IS NULL OR t.id=?) ORDER BY t.start_date,c.code""",(_student_id(),term,term)).fetchall()
 return render_template('schedule.html',rows=rows,terms=terms,selected_term=term)
@bp.post(
    "/withdraw/<int(min=1, max=9223372036854775807):term_id>"
    "/<int(min=1, max=9223372036854775807):section_id>"
)
@role_required("student")
def withdraw(term_id, section_id):
    try:
        course_code = withdraw_from_section(_student_id(), term_id, section_id)
    except ValueError as error:
        flash(str(error), "error")
    else:
        flash(f"Withdrew from {course_code}. Seat availability updated.", "success")

    return redirect(url_for("registration_views.schedule", term=term_id))
@bp.get('/availability')
@role_required('student')
def availability():
 terms=get_db().execute('SELECT id,name FROM terms ORDER BY start_date DESC').fetchall();term=request.args.get('term',type=int)
 return render_template('availability.html',rows=_sections(term),terms=terms,selected_term=term)
@bp.get('/requirements')
@role_required('student')
def requirements():
 rows=get_db().execute("SELECT c.code,c.title,cr.requirement_type,r.code required_code,r.title required_title FROM course_requirements cr JOIN courses c ON c.id=cr.course_id JOIN courses r ON r.id=cr.required_course_id ORDER BY c.code,cr.requirement_type,r.code").fetchall()
 return render_template('student_requirements.html',rows=rows)
