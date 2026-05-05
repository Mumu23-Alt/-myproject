import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


@pytest.mark.django_db
class TestChangePassword:
    def test_requires_correct_old_password(self, client):
        user = User.objects.create_user(username="alice",
                                        password="OldPass123!")
        client.login(username="alice", password="OldPass123!")
        resp = client.post(reverse("change_password"), {
            "old_password": "WRONG_PASSWORD",
            "new_password": "NewPass456!",
            "confirm_password": "NewPass456!",
        })


        assert resp.status_code == 200
        user.refresh_from_db()
        assert user.check_password("OldPass123!")
        assert not user.check_password("NewPass456!")
