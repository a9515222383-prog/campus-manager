# 📅 Update Render with Calendar Picker

## Quick Update Instructions

Since I cannot push to GitHub (token expired), here's how to manually update the live Render app:

### Option A: Via Render Shell (Recommended)

1. **Go to Render Dashboard** → Your `hostelos` service
2. **Click "Shell" tab** (it opens a terminal in your browser)
3. **Copy and paste this entire block:**

```bash
cat > app/templates/gate_pass/student/create.html << 'ENDOFFILE'
{% extends "base.html" %}
{% block title %}Request Gate Pass{% endblock %}

{% block extra_css %}
<!-- Flatpickr CSS for date/time picker -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/flatpickr/dist/flatpickr.min.css">
{% endblock %}

{% block content %}
<nav aria-label="breadcrumb" class="mb-4">
  <ol class="breadcrumb">
    <li class="breadcrumb-item"><a href="{{ url_for('gate_pass.index') }}">Gate Passes</a></li>
    <li class="breadcrumb-item active">New Request</li>
  </ol>
</nav>

<div class="row justify-content-center">
  <div class="col-lg-8">
    <div class="card">
      <div class="card-header">
        <h5 class="mb-0">Request Gate Pass</h5>
      </div>
      <div class="card-body">
        <div class="alert alert-info">
          <i class="bi bi-info-circle me-2"></i>
          <strong>Note:</strong> Your request will be reviewed by the warden. Once approved, you'll receive a QR code to scan at the gate.
        </div>

        <form method="post">
          {{ form.hidden_tag() }}
          
          <div class="row g-3">
            <div class="col-md-6">
              <label class="form-label">{{ form.purpose.label }}</label>
              {{ form.purpose(class="form-select" + (" is-invalid" if form.purpose.errors else "")) }}
              {% if form.purpose.errors %}
                <div class="invalid-feedback">{{ form.purpose.errors[0] }}</div>
              {% endif %}
            </div>
            <div class="col-md-6">
              <label class="form-label">{{ form.emergency_contact.label }}</label>
              {{ form.emergency_contact(class="form-control" + (" is-invalid" if form.emergency_contact.errors else "")) }}
              {% if form.emergency_contact.errors %}
                <div class="invalid-feedback">{{ form.emergency_contact.errors[0] }}</div>
              {% endif %}
            </div>
            <div class="col-12">
              <label class="form-label">{{ form.destination.label }}</label>
              {{ form.destination(class="form-control" + (" is-invalid" if form.destination.errors else "")) }}
              {% if form.destination.errors %}
                <div class="invalid-feedback">{{ form.destination.errors[0] }}</div>
              {% endif %}
            </div>
            <div class="col-md-6">
              <label class="form-label">{{ form.departure_date.label }}</label>
              <div class="input-group">
                {{ form.departure_date(class="form-control datetime-picker" + (" is-invalid" if form.departure_date.errors else ""), id="departure_date", placeholder="Select date & time") }}
                <span class="input-group-text"><i class="bi bi-calendar3"></i></span>
              </div>
              {% if form.departure_date.errors %}
                <div class="invalid-feedback d-block">{{ form.departure_date.errors[0] }}</div>
              {% endif %}
            </div>
            <div class="col-md-6">
              <label class="form-label">{{ form.expected_return_date.label }}</label>
              <div class="input-group">
                {{ form.expected_return_date(class="form-control datetime-picker" + (" is-invalid" if form.expected_return_date.errors else ""), id="expected_return_date", placeholder="Select date & time") }}
                <span class="input-group-text"><i class="bi bi-calendar3"></i></span>
              </div>
              {% if form.expected_return_date.errors %}
                <div class="invalid-feedback d-block">{{ form.expected_return_date.errors[0] }}</div>
              {% endif %}
            </div>
            <div class="col-12">
              <label class="form-label">{{ form.remarks.label }}</label>
              {{ form.remarks(class="form-control" + (" is-invalid" if form.remarks.errors else ""), rows="3") }}
              {% if form.remarks.errors %}
                <div class="invalid-feedback">{{ form.remarks.errors[0] }}</div>
              {% endif %}
            </div>
          </div>

          <div class="d-flex gap-2 mt-4">
            <button type="submit" class="btn btn-primary">
              <i class="bi bi-send me-1"></i> Submit Request
            </button>
            <a href="{{ url_for('gate_pass.index') }}" class="btn btn-outline-secondary">Cancel</a>
          </div>
        </form>
      </div>
    </div>
  </div>
</div>
{% endblock %}

{% block extra_js %}
<!-- Flatpickr JS for date/time picker -->
<script src="https://cdn.jsdelivr.net/npm/flatpickr"></script>
<script>
document.addEventListener('DOMContentLoaded', function() {
    // Initialize departure date picker
    const departureDate = flatpickr("#departure_date", {
        enableTime: true,
        dateFormat: "Y-m-d H:i",
        time_24hr: true,
        minDate: "today",
        defaultDate: new Date(),
        onChange: function(selectedDates) {
            // Set minimum return date to selected departure date
            if (selectedDates.length > 0) {
                returnDate.set('minDate', selectedDates[0]);
            }
        }
    });
    
    // Initialize return date picker
    const returnDate = flatpickr("#expected_return_date", {
        enableTime: true,
        dateFormat: "Y-m-d H:i",
        time_24hr: true,
        minDate: "today",
        defaultDate: new Date(Date.now() + 86400000) // Tomorrow
    });
});
</script>
{% endblock %}
ENDOFFILE
```

4. **Press Enter** - the file will be updated
5. **Render will auto-detect the change** and redeploy (takes ~2 minutes)
6. **Done!** The calendar picker will now work

---

## What This Adds:

✅ **Calendar Icon** - Visual indicator next to date fields  
✅ **Date & Time Picker** - Click to open calendar  
✅ **Today Minimum** - Can't select past dates  
✅ **Smart Defaults** - Departure=today, Return=tomorrow  
✅ **Validation** - Return date must be after departure  

---

## Alternative: Wait for GitHub Token

If you prefer, you can:
1. Generate a new GitHub token
2. Push the changes from your local machine
3. Render will auto-deploy from GitHub

But the shell method above is faster!
