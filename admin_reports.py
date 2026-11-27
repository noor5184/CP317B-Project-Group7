"""Administrator enrollment/seat report."""
from flask import Blueprint,render_template,request
from auth import role_required
from db import get_db
bp=Blueprint('admin_reports',__name__,url_prefix='/admin/reports')
@bp.get('/enrollment')
@role_required('admin')
def enrollment():
 terms=get_db().execute('SELECT id,name FROM terms ORDER BY start_date DESC').fetchall();term=request.args.get('term',type=int)
 rows=[]
 if term: rows=get_db().execute("SELECT c.code course_code,c.title,sec.code section_code,sec.capacity,(SELECT COUNT(*) FROM enrollments e WHERE e.section_id=sec.id) enrolled,sec.capacity-(SELECT COUNT(*) FROM enrollments e WHERE e.section_id=sec.id) remaining,sec.meeting_days,sec.start_time,sec.end_time FROM sections sec JOIN courses c ON c.id=sec.course_id WHERE sec.term_id=? ORDER BY c.code,sec.code",(term,)).fetchall()
 return render_template('enrollment_report.html',terms=terms,rows=rows,selected_term=term)
