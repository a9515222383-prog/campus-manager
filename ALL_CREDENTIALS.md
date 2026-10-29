# 🔑 HostelOS - All Login Credentials

## Complete List of Test Accounts

---

## 👨‍💼 Admin Account (Full System Access)

**Super Admin:**
- **Email:** `admin@hostelos.local`
- **Password:** `ChangeMe123!`
- **Access:** Complete system control, all modules

---

## 🎓 Student Accounts

**Student 1:**
- **Email:** `student1@example.com`
- **Password:** `Student123!`
- **Roll No:** CS2021001
- **Access:** Student dashboard, room booking, gate pass, complaints, sports

**Student 2:**
- **Email:** `student2@example.com`
- **Password:** `Student123!`
- **Roll No:** CS2021002
- **Access:** Same as Student 1

**Student 3:**
- **Email:** `student3@example.com`
- **Password:** `Student123!`
- **Roll No:** CS2021003
- **Access:** Same as Student 1

---

## 🏢 Staff Accounts

### Warden
- **Email:** `warden@hostelos.local`
- **Password:** `Warden123!`
- **Name:** John Warden
- **Access:** 
  - View students and rooms
  - **Approve/reject gate passes**
  - View gate pass history
  - Manage complaints
  - View reports

### Security
- **Email:** `security@hostelos.local`
- **Password:** `Security123!`
- **Name:** Mike Security
- **Access:** 
  - **Scan QR codes** (gate pass entry/exit)
  - View gate passes
  - Security dashboard

### Mess Manager
- **Email:** `mess@hostelos.local`
- **Password:** `Mess123!`
- **Name:** Sarah Manager
- **Access:** 
  - **Create/edit mess menus**
  - Mark meal attendance
  - **Generate mess bills**
  - Manage inventory
  - View reports

### Accountant
- **Email:** `accountant@hostelos.local`
- **Password:** `Account123!`
- **Name:** David Finance
- **Access:** 
  - **Create invoices**
  - **Record payments**
  - Manage fee structures
  - View financial reports
  - Export data

---

## 📋 Quick Reference Table

| Role | Email | Password | Key Features |
|------|-------|----------|--------------|
| Super Admin | admin@hostelos.local | ChangeMe123! | Everything |
| Warden | warden@hostelos.local | Warden123! | Gate pass approval |
| Security | security@hostelos.local | Security123! | QR code scanning |
| Mess Manager | mess@hostelos.local | Mess123! | Menu & billing |
| Accountant | accountant@hostelos.local | Account123! | Finance |
| Student 1 | student1@example.com | Student123! | Student portal |
| Student 2 | student2@example.com | Student123! | Student portal |
| Student 3 | student3@example.com | Student123! | Student portal |

---

## 🎯 Role-Based Access Summary

### 🔴 Super Admin
- User management
- Hostel configuration
- All gate pass operations
- All financial operations
- All mess operations
- All reports and analytics

### 🟠 Warden
- View students and rooms
- **Approve gate pass requests** ⭐
- View active/overdue passes
- Manage complaints
- View reports

### 🟡 Security
- **Scan QR codes at gate** ⭐
- Record entry/exit
- View gate pass details
- Real-time scanning feedback

### 🟢 Mess Manager
- **Create daily menus** ⭐
- Mark meal attendance
- **Generate monthly bills** ⭐
- Track inventory
- Low stock alerts

### 🔵 Accountant
- **Create invoices** ⭐
- **Record payments** ⭐
- Manage fee structures
- Financial reports
- Payment history

### 🟣 Student
- Profile management
- Room search & booking
- **Request gate passes** ⭐
- View invoices & bills
- Submit complaints
- Book sports facilities

---

## 🌟 Testing Workflows

### Gate Pass Workflow
1. **Student** (`student1@example.com`) - Request gate pass
2. **Warden** (`warden@hostelos.local`) - Approve request
3. **Security** (`security@hostelos.local`) - Scan QR on exit/entry

### Finance Workflow
1. **Accountant** (`accountant@hostelos.local`) - Create invoice
2. **Student** (`student1@example.com`) - View invoice
3. **Accountant** - Record payment
4. **Student** - Confirm payment received

### Mess Workflow
1. **Mess Manager** (`mess@hostelos.local`) - Create menu
2. **Mess Manager** - Mark attendance
3. **Mess Manager** - Generate monthly bills
4. **Student** (`student1@example.com`) - View mess bill

---

## 💡 Pro Tips

1. **Start with Admin** - Set up hostels and rooms first
2. **Test Gate Pass** - Most complete workflow demonstration
3. **Finance Flow** - Create invoice → Record payment
4. **Mess System** - Create menu → Mark attendance → Generate bills

---

## 🔒 Security Notes

All passwords follow the pattern:
- **Format:** `RoleName123!`
- **Requirements:** 
  - Minimum 8 characters ✅
  - Uppercase letter ✅
  - Lowercase letter ✅
  - Digit ✅
  - Special character ✅

---

## 🚀 Access URL

**Application:** http://localhost:5000

---

**Note:** These are test credentials for development. Change all passwords in production!

