import pytest
from app.models.user import User
from app.extensions import db

def test_app_starts(app):
    assert app is not None

def test_login_page(client):
    resp = client.get('/auth/login')
    assert resp.status_code == 200
