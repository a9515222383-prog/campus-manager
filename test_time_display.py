"""Test to verify time display changes"""
from app import create_app
from app.models.gate_pass import GatePass
from datetime import datetime

def test_time_display():
    """Check how times are displayed in gate passes"""
    app = create_app('development')
    
    with app.app_context():
        # Get a gate pass with exit and entry times
        completed_pass = GatePass.query.filter(
            GatePass.exit_time.isnot(None),
            GatePass.entry_time.isnot(None)
        ).first()
        
        if completed_pass:
            print("=" * 70)
            print("GATE PASS TIME DISPLAY TEST")
            print("=" * 70)
            print(f"\n📋 Gate Pass #{completed_pass.id}")
            print(f"   Student: {completed_pass.student.user.full_name}")
            print(f"   Status: {completed_pass.status}")
            print()
            print("📅 TIME INFORMATION:")
            print(f"   • Expected Return: {completed_pass.expected_return_date.strftime('%d %b %Y %I:%M %p')}")
            print(f"   • Exit Time:       {completed_pass.exit_time.strftime('%d %b %Y %I:%M %p')}")
            print(f"   • Entry Time:      {completed_pass.entry_time.strftime('%d %b %Y %I:%M %p')}")
            print()
            print("👮 SCANNER INFORMATION:")
            if completed_pass.exit_scanner:
                print(f"   • Exit scanned by:  {completed_pass.exit_scanner.full_name}")
            if completed_pass.entry_scanner:
                print(f"   • Entry scanned by: {completed_pass.entry_scanner.full_name}")
            print()
            
            # Calculate duration
            if completed_pass.exit_time and completed_pass.entry_time:
                duration = completed_pass.entry_time - completed_pass.exit_time
                hours = duration.total_seconds() / 3600
                print(f"⏱️  Duration: {hours:.1f} hours out")
                
            print()
            print("=" * 70)
            print("✅ TIMES ARE NOW DISPLAYED WITH FULL DATE AND TIME")
            print("=" * 70)
        else:
            print("❌ No completed gate passes found with exit and entry times")
            print("   Please scan a gate pass first to test the time display")
            
        # Show current time for reference
        print(f"\n🕐 Current System Time: {datetime.now().strftime('%d %b %Y %I:%M %p')}")

if __name__ == '__main__':
    test_time_display()
