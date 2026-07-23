from django.contrib.auth.models import Group, User
from django.test import TestCase

from .models import AdminAuditLog, CommunityPost


class ManagementAccessTest(TestCase):
    password = "manager-pass-123"

    def setUp(self):
        self.target = User.objects.create_user(username="managed-user", password="target-pass-123")

    def make_manager(self, username, role=None, superuser=False):
        manager = User.objects.create_user(
            username=username,
            password=self.password,
            is_staff=True,
            is_superuser=superuser,
        )
        if role:
            manager.groups.add(Group.objects.get(name=role))
        return manager

    def test_staff_without_role_cannot_open_management(self):
        manager = self.make_manager("unassigned-staff")
        self.client.force_login(manager)

        self.assertEqual(self.client.get("/management/").status_code, 403)

    def test_read_only_analyst_cannot_run_user_actions(self):
        manager = self.make_manager("analyst", "Analyst")
        self.client.force_login(manager)

        self.assertEqual(self.client.get("/management/users/").status_code, 200)
        response = self.client.post(
            f"/management/users/{self.target.pk}/action/",
            {"action": "toggle_active", "reason": "Support review", "admin_password": self.password},
        )
        self.assertEqual(response.status_code, 403)
        self.target.refresh_from_db()
        self.assertTrue(self.target.is_active)

    def test_wrong_password_rejects_sensitive_action_without_audit(self):
        manager = self.make_manager("user-manager-wrong", "User Manager")
        self.client.force_login(manager)

        response = self.client.post(
            f"/management/users/{self.target.pk}/action/",
            {"action": "toggle_active", "reason": "Requested suspension", "admin_password": "wrong"},
        )

        self.assertRedirects(response, "/management/users/")
        self.target.refresh_from_db()
        self.assertTrue(self.target.is_active)
        self.assertFalse(AdminAuditLog.objects.exists())

    def test_authorized_action_changes_user_and_creates_audit(self):
        manager = self.make_manager("user-manager-ok", "User Manager")
        self.client.force_login(manager)

        response = self.client.post(
            f"/management/users/{self.target.pk}/action/",
            {
                "action": "toggle_active",
                "reason": "Repeated policy violation",
                "admin_password": self.password,
            },
            REMOTE_ADDR="127.0.0.1",
        )

        self.assertRedirects(response, "/management/users/")
        self.target.refresh_from_db()
        self.assertFalse(self.target.is_active)
        audit = AdminAuditLog.objects.get()
        self.assertEqual(audit.actor, manager)
        self.assertEqual(audit.action, "user.activation_changed")
        self.assertEqual(audit.target_id, str(self.target.pk))
        self.assertEqual(audit.reason, "Repeated policy violation")
        self.assertEqual(audit.ip_address, "127.0.0.1")


class CommunityModerationPrivacyTest(TestCase):
    def setUp(self):
        self.author = User.objects.create_user(username="post-author", password="pass12345")
        self.viewer = User.objects.create_user(username="post-viewer", password="pass12345")
        self.hidden_post = CommunityPost.objects.create(
            user=self.author,
            caption="private moderation evidence",
            status="hidden",
        )
        self.client.force_login(self.viewer)

    def test_hidden_post_is_not_rendered_or_interactive(self):
        page = self.client.get("/community/")
        like = self.client.post(f"/community/{self.hidden_post.pk}/like/")
        comment = self.client.post(
            "/community/",
            {"form_type": "comment", "post_id": self.hidden_post.pk, "text": "Should not be saved"},
        )

        self.assertEqual(page.status_code, 200)
        self.assertNotContains(page, "private moderation evidence")
        self.assertEqual(like.status_code, 404)
        self.assertEqual(comment.status_code, 404)
        self.assertFalse(self.hidden_post.comments.exists())
