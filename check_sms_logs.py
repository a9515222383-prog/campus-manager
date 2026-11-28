"""
Run a test gate pass workflow and show SMS previews
This simulates what SMS would be sent without actually sending them
"""
import os
os.environ.setdefault('FLASK_ENV', 'development')

from dotenv import load_dotenv
load_dotenv()

from app.services.sms_service import sms_service

print("=" * 70)
print("SMS PREVIEW TEST - See what messages would be sent")
print("=" * 70)

print("\n1. SMS Service Status:")
print(f"   Provider: {sms_service.provider}")
print(f"   Enabled: {sms_service.enabled}")
if not sms_service.enabled:
    print("   Status: LOG-ONLY MODE (no real SMS sent)")
else:
    print("   Status: LIVE MODE (real SMS will be sent)")

print("\n2. Simulating Exit SMS:")
print("-" * 70)
sms_service.send_gate_pass_exit_notification(
    student_name="Rahul Sharma",
    parent_phone="9515222383",
    destination="Home",
    exit_time="30-Oct-2026 02:30 PM"
)

print("\n3. Simulating Entry SMS (On-Time):")
print("-" * 70)
sms_service.send_gate_pass_entry_notification(
    student_name="Rahul Sharma",
    parent_phone="9515222383",
    entry_time="30-Oct-2026 06:45 PM",
    status="on-time"
)

print("\n4. Simulating Entry SMS (Late):")
print("-" * 70)
sms_service.send_gate_pass_entry_notification(
    student_name="Rahul Sharma",
    parent_phone="9515222383",
    entry_time="30-Oct-2026 10:30 PM",
    status="late"
)

print("\n" + "=" * 70)
print("SMS PREVIEW COMPLETE")
print("=" * 70)

if not sms_service.enabled:
    print("\nThese messages were logged (not sent).")
    print("To send real SMS:")
    print("1. Sign up: https://www.twilio.com/try-twilio")
    print("2. Add credentials to .env file")
    print("3. Verify your phone: +919515222383")
    print("4. Restart and test again - real SMS will be sent!")
else:
    print("\nReal SMS were sent to: +919515222383")
    print("Check your phone!")
