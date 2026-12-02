"""Models Viewer Route - View all database models at once"""
from flask import render_template
from flask_login import login_required, current_user
from app.admin import admin_bp
from app.models.user import User
from app.models.student import StudentProfile, RoomAllocation
from app.models.hostel import Hostel, Room
from app.models.gate_pass import GatePass
from app.models.finance import FeeStructure, Invoice, Payment
from app.models.complaint import Complaint
from app.models.mess import MessMenu, MessAttendance
from app.models.attendance import Attendance
from app.models.audit import AuditLog


@admin_bp.route('/models-viewer')
@login_required
def models_viewer():
    """View all models and their data - accessible to all logged in users"""
    
    # Fetch all data
    data = {
        'users': User.query.all(),
        'students': StudentProfile.query.all(),
        'hostels': Hostel.query.all(),
        'rooms': Room.query.all(),
        'room_allocations': RoomAllocation.query.all(),
        'gate_passes': GatePass.query.all(),
        'fee_structures': FeeStructure.query.all(),
        'invoices': Invoice.query.all(),
        'payments': Payment.query.all(),
        'complaints': Complaint.query.all(),
        'mess_menu': MessMenu.query.all(),
        'mess_attendance': MessAttendance.query.all(),
        'attendance': Attendance.query.all(),
        'audit_logs': AuditLog.query.limit(100).all(),  # Limit audit logs
    }
    
    # Calculate stats
    stats = {
        'users': len(data['users']),
        'students': len(data['students']),
        'gate_passes': len(data['gate_passes']),
        'rooms': len(data['rooms']),
        'invoices': len(data['invoices']),
        'complaints': len(data['complaints']),
    }
    
    return render_template('admin/models_viewer.html', data=data, stats=stats)
