import pytest
from app.models.user import User, Role
from app.models.hostel import Hostel, Building, Floor, Room, Bed


class TestAdminDashboard:
    def test_admin_dashboard_requires_permission(self, client, test_user):
        """Admin dashboard should require admin.view permission"""
        # Login as regular student
        client.post("/auth/login", data={"email": "student@example.com", "password": "TestStudent123!"})
        response = client.get("/admin/")
        assert response.status_code == 302
        assert "dashboard" in response.location  # Redirected to main dashboard
        
    def test_admin_dashboard_accessible(self, client, admin_user):
        """Admin with permission can access dashboard"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        response = client.get("/admin/")
        assert response.status_code == 200
        assert b"Admin Dashboard" in response.data


class TestUserManagement:
    def test_users_list_requires_permission(self, client, test_user):
        """User list should require admin.manage_users permission"""
        client.post("/auth/login", data={"email": "student@example.com", "password": "TestStudent123!"})
        response = client.get("/admin/users")
        assert response.status_code == 302
        
    def test_users_list_accessible(self, client, admin_user):
        """Admin can view users list"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        response = client.get("/admin/users")
        assert response.status_code == 200
        assert b"User Management" in response.data
        
    def test_create_user(self, client, admin_user, db):
        """Admin can create new user"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        student_role = Role.query.filter_by(name="student").first()
        
        response = client.post("/admin/users/create", data={
            "email": "newstudent@example.com",
            "username": "newstudent",
            "first_name": "New",
            "last_name": "Student",
            "password": "TestPass123!",
            "phone": "9999999999",
            "is_active": True,
            "roles": [student_role.id],
        }, follow_redirects=True)
        
        assert response.status_code == 200
        user = User.query.filter_by(email="newstudent@example.com").first()
        assert user is not None
        assert user.username == "newstudent"
        assert user.has_role("student")
        
    def test_edit_user(self, client, admin_user, test_user, db):
        """Admin can edit existing user"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        response = client.post(f"/admin/users/{test_user.id}/edit", data={
            "email": test_user.email,
            "username": test_user.username,
            "first_name": "Updated",
            "last_name": "Name",
            "phone": "1234567890",
            "is_active": True,
            "is_verified": True,
            "roles": [r.id for r in test_user.roles],
        }, follow_redirects=True)
        
        assert response.status_code == 200
        db.session.refresh(test_user)
        assert test_user.first_name == "Updated"
        assert test_user.last_name == "Name"
        
    def test_toggle_user_status(self, client, admin_user, test_user, db):
        """Admin can activate/deactivate users"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        original_status = test_user.is_active
        
        response = client.post(f"/admin/users/{test_user.id}/toggle", follow_redirects=True)
        assert response.status_code == 200
        db.session.refresh(test_user)
        assert test_user.is_active != original_status
        
    def test_cannot_deactivate_self(self, client, admin_user, db):
        """Admin cannot deactivate their own account"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        response = client.post(f"/admin/users/{admin_user.id}/toggle", follow_redirects=True)
        assert response.status_code == 200
        assert b"cannot deactivate your own account" in response.data
        db.session.refresh(admin_user)
        assert admin_user.is_active is True


class TestHostelManagement:
    def test_hostels_list_requires_permission(self, client, test_user):
        """Hostel list requires admin.manage_hostels permission"""
        client.post("/auth/login", data={"email": "student@example.com", "password": "TestStudent123!"})
        response = client.get("/admin/hostels")
        assert response.status_code == 302
        
    def test_hostels_list_accessible(self, client, admin_user):
        """Admin can view hostels list"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        response = client.get("/admin/hostels")
        assert response.status_code == 200
        assert b"Hostel Management" in response.data
        
    def test_create_hostel(self, client, admin_user, db):
        """Admin can create new hostel"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        response = client.post("/admin/hostels/create", data={
            "name": "Test Hostel",
            "code": "TH01",
            "gender": "male",
            "total_capacity": 100,
            "phone": "1234567890",
            "address": "Test Address",
            "is_active": True,
        }, follow_redirects=True)
        
        assert response.status_code == 200
        hostel = Hostel.query.filter_by(code="TH01").first()
        assert hostel is not None
        assert hostel.name == "Test Hostel"
        
    def test_create_building(self, client, admin_user, test_hostel, db):
        """Admin can create building in hostel"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        response = client.post(f"/admin/hostels/{test_hostel.id}/buildings/create", data={
            "name": "Block A",
            "code": "BA",
            "total_floors": 3,
            "is_active": True,
        }, follow_redirects=True)
        
        assert response.status_code == 200
        building = Building.query.filter_by(code="BA").first()
        assert building is not None
        assert building.total_floors == 3
        # Check floors were auto-created
        floors = Floor.query.filter_by(building_id=building.id).all()
        assert len(floors) == 3
        
    def test_create_room(self, client, admin_user, test_hostel, db):
        """Admin can create room on floor"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        # Create building and floor first
        building = Building(
            hostel_id=test_hostel.id,
            name="Block B",
            code="BB",
            total_floors=1,
            is_active=True
        )
        db.session.add(building)
        db.session.commit()
        
        floor = Floor(
            building_id=building.id,
            floor_number=0,
            name="Ground Floor",
            is_active=True
        )
        db.session.add(floor)
        db.session.commit()
        
        response = client.post(f"/admin/floors/{floor.id}/rooms/create", data={
            "room_number": "101",
            "room_type": "standard",
            "capacity": 2,
            "monthly_rent": 5000,
            "amenities": "AC, Wi-Fi",
            "is_active": True,
        }, follow_redirects=True)
        
        assert response.status_code == 200
        room = Room.query.filter_by(room_number="101").first()
        assert room is not None
        assert room.capacity == 2
        assert len(room.beds.all()) == 2  # Beds auto-created


class TestRolesView:
    def test_roles_list_requires_permission(self, client, test_user):
        """Roles list requires admin.manage_roles permission"""
        client.post("/auth/login", data={"email": "student@example.com", "password": "TestStudent123!"})
        response = client.get("/admin/roles")
        assert response.status_code == 302
        
    def test_roles_list_accessible(self, client, admin_user):
        """Admin can view roles list"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        response = client.get("/admin/roles")
        assert response.status_code == 200
        assert b"Roles & Permissions" in response.data


class TestSearchAndFilters:
    def test_user_search(self, client, admin_user, test_user):
        """Search users by email/username/name"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        response = client.get(f"/admin/users?search={test_user.username}")
        assert response.status_code == 200
        assert test_user.username.encode() in response.data
        
    def test_user_role_filter(self, client, admin_user, test_user):
        """Filter users by role"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        role_name = test_user.roles[0].name
        response = client.get(f"/admin/users?role={role_name}")
        assert response.status_code == 200
        
    def test_user_status_filter(self, client, admin_user):
        """Filter users by active status"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        response = client.get("/admin/users?status=active")
        assert response.status_code == 200


class TestPagination:
    def test_users_pagination(self, client, admin_user, db):
        """Users list should paginate"""
        client.post("/auth/login", data={"email": "admin@example.com", "password": "TestAdmin123!"})
        # Create many users to test pagination
        student_role = Role.query.filter_by(name="student").first()
        for i in range(25):
            user = User(
                email=f"student{i}@example.com",
                username=f"student{i}",
                first_name=f"Student",
                last_name=f"{i}",
                is_active=True
            )
            user.set_password("Test123!")
            user.roles.append(student_role)
            db.session.add(user)
        db.session.commit()
        
        response = client.get("/admin/users?page=1")
        assert response.status_code == 200
        assert b"page=2" in response.data or b"Next" in response.data
