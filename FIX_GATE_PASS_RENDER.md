# Fix Gate Pass Form on Render

## Problem
Gate pass requests are not appearing in the warden's pending view because the form doesn't have a working date picker on Render.

## Root Cause
The calendar picker updates were made locally but haven't been deployed to Render yet (GitHub token expired).

## Quick Fix - Update Files on Render

### Option 1: Use Render Shell (Fastest)

1. Go to your Render dashboard: https://dashboard.render.com
2. Select your HostelOS service
3. Click "Shell" tab (top right)
4. Run these commands:

```bash
# Update the gate pass create template
cat > app/templates/gate_pass/student/create.html << 'TEMPLATE_EOF'
{% extends "base.html" %}
{% block title %}Request Gate Pass{% endblock %}

{% block extra_css %}
<!-- Flatpickr CSS for date/time picker -->
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/flatpickr/dist/flatpickr.min.css">
<style>
  .input-group .flatpickr-input {
    border-top-right-radius: 0;
    border-bottom-right-radius: 0;
  }
</style>
{% endblock %}

{% block content %}
<div class="container-fluid">
  <div class="row justify-content-center">
    <div class="col-lg-8">
      <div class="d-flex align-items-center mb-4">
        <a href="{{ url_for('gate_pass.index') }}" class="btn btn-outline-secondary btn-sm me-3">
          <i class="bi bi-arrow-left"></i>
        </a>
        <h2 class="mb-0">Request Gate Pass</h2>
      </div>

      <div class="card">
        <div class="card-body p-4">
          <form method="POST" action="{{ url_for('gate_pass.create') }}">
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
TEMPLATE_EOF

# Trigger a redeploy
touch app/__init__.py
```

2. Render will detect the file change and redeploy automatically

### Option 2: Manual Redeploy (Easier)

1. Go to Render Dashboard → Your Service
2. Click "Manual Deploy" → "Deploy latest commit"
3. This will trigger Render to pull the latest code from GitHub (but this won't work since we haven't pushed yet)

### Option 3: Push to GitHub First (Requires New Token)

If you want to push from local to GitHub first:

1. Generate a new GitHub Personal Access Token:
   - Go to: https://github.com/settings/tokens
   - Click "Generate new token" → "Generate new token (classic)"
   - Select scopes: `repo` (full control)
   - Generate and copy the token

2. Push the changes:
```bash
git add .
git commit -m "Add calendar picker to gate pass form"
git push origin main
```

3. Render will auto-deploy the changes

## Testing After Fix

1. Login as a student: student1@example.com / Student123!
2. Go to Gate Pass → Request New Pass
3. You should now see calendar pickers for departure/return dates
4. Fill the form and submit
5. Login as warden: warden@hostelos.local / Warden123!
6. Go to Gate Pass → Pending Requests
7. You should see the request

## What Was Fixed

- Added Flatpickr calendar library for date/time selection
- Date inputs now show a calendar picker instead of empty text fields
- Validation ensures departure date < return date
- Format matches what the form expects: YYYY-MM-DD HH:MM
