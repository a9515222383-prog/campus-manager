"""Sports service layer for HostelOS."""
from datetime import datetime, date
from app.extensions import db
from app.models import SportsFacility, SportsBooking


def generate_booking_number():
    """Generate unique booking number."""
    last_booking = SportsBooking.query.order_by(SportsBooking.id.desc()).first()
    if last_booking:
        last_num = int(last_booking.booking_number.split("-")[1])
        new_num = last_num + 1
    else:
        new_num = 1
    return f"SPT-{new_num:06d}"


def create_facility(name, facility_type, sport_type, capacity, description=None):
    """Create a new sports facility."""
    facility = SportsFacility(
        name=name,
        facility_type=facility_type,
        sport_type=sport_type,
        capacity=capacity,
        description=description
    )
    
    db.session.add(facility)
    db.session.commit()
    
    return facility


def create_booking(facility_id, student_id, booking_date, start_time, end_time, 
                  participants_count, purpose=None):
    """Create a new sports booking."""
    # Check for conflicts
    conflicts = SportsBooking.query.filter(
        SportsBooking.facility_id == facility_id,
        SportsBooking.booking_date == booking_date,
        SportsBooking.status == "confirmed",
        SportsBooking.start_time < end_time,
        SportsBooking.end_time > start_time
    ).first()
    
    if conflicts:
        raise ValueError("Time slot already booked")
    
    booking = SportsBooking(
        booking_number=generate_booking_number(),
        facility_id=facility_id,
        student_id=student_id,
        booking_date=booking_date,
        start_time=start_time,
        end_time=end_time,
        participants_count=participants_count,
        purpose=purpose
    )
    
    db.session.add(booking)
    db.session.commit()
    
    return booking


def cancel_booking(booking_id, reason=None):
    """Cancel a booking."""
    booking = SportsBooking.query.get_or_404(booking_id)
    
    if booking.status != "confirmed":
        raise ValueError("Only confirmed bookings can be cancelled")
    
    booking.status = "cancelled"
    booking.cancelled_at = datetime.utcnow()
    booking.cancellation_reason = reason
    
    db.session.commit()
    
    return booking


def get_student_bookings(student_id):
    """Get bookings for a student."""
    return SportsBooking.query.filter_by(student_id=student_id).order_by(
        SportsBooking.booking_date.desc(),
        SportsBooking.start_time.desc()
    ).all()


def get_facility_bookings(facility_id, booking_date=None):
    """Get bookings for a facility."""
    query = SportsBooking.query.filter_by(
        facility_id=facility_id,
        status="confirmed"
    )
    
    if booking_date:
        query = query.filter_by(booking_date=booking_date)
    
    return query.order_by(SportsBooking.start_time).all()


def get_available_facilities(booking_date=None, start_time=None, end_time=None):
    """Get available facilities for a time slot."""
    facilities = SportsFacility.query.filter_by(is_active=True).all()
    
    if not booking_date or not start_time or not end_time:
        return facilities
    
    # Filter out booked facilities
    available = []
    for facility in facilities:
        conflicts = SportsBooking.query.filter(
            SportsBooking.facility_id == facility.id,
            SportsBooking.booking_date == booking_date,
            SportsBooking.status == "confirmed",
            SportsBooking.start_time < end_time,
            SportsBooking.end_time > start_time
        ).first()
        
        if not conflicts:
            available.append(facility)
    
    return available


def get_booking_stats():
    """Get booking statistics."""
    today = date.today()
    
    total = SportsBooking.query.count()
    upcoming = SportsBooking.query.filter(
        SportsBooking.booking_date >= today,
        SportsBooking.status == "confirmed"
    ).count()
    completed = SportsBooking.query.filter_by(status="completed").count()
    cancelled = SportsBooking.query.filter_by(status="cancelled").count()
    
    return {
        "total": total,
        "upcoming": upcoming,
        "completed": completed,
        "cancelled": cancelled
    }
