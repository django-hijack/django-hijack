import logging
from unittest.mock import MagicMock

import pytest
from django.contrib import admin
from django.contrib.admin.models import CHANGE, LogEntry
from django.contrib.auth.admin import UserAdmin
from django.contrib.contenttypes.models import ContentType
from django.test import Client
from django.urls import reverse, reverse_lazy

from hijack.admin_log import HijackLogEntry
from hijack.contrib import admin as hijack_admin
from hijack.contrib.admin.admin import HijackUserAdminMixin
from hijack.contrib.admin.apps import HijackAdminConfig
from tests.test_app.models import CustomUser, Post


class TestHijackLogEntry:
    ACQUIRE_URL = reverse_lazy("hijack:acquire")
    RELEASE_URL = reverse_lazy("hijack:release")

    def test_log_started__log_entry(self, admin_client, admin_user, bob):
        assert (
            admin_client.post(self.ACQUIRE_URL, {"user_pk": bob.pk}).status_code == 302
        )
        log_entry = LogEntry.objects.get()
        assert log_entry.user == admin_user
        assert log_entry.content_type == ContentType.objects.get_for_model(
            bob, for_concrete_model=False
        )
        assert log_entry.object_id == str(bob.pk)
        assert log_entry.object_repr == str(bob)
        assert log_entry.action_flag == CHANGE
        assert log_entry.get_action_flag_display() == "Change"
        assert str(log_entry) == (f"Changed “bob” — {HijackLogEntry.STARTED}")
        assert log_entry.change_message == HijackLogEntry.STARTED

    def test_log_ended__log_entry(self, admin_client, admin_user, bob):
        assert (
            admin_client.post(self.ACQUIRE_URL, {"user_pk": bob.pk}).status_code == 302
        )
        assert admin_client.post(self.RELEASE_URL).status_code == 302

        log_entry = LogEntry.objects.get(change_message=HijackLogEntry.ENDED)
        assert log_entry.user == admin_user
        assert log_entry.content_type == ContentType.objects.get_for_model(
            bob, for_concrete_model=False
        )
        assert log_entry.object_id == str(bob.pk)
        assert log_entry.object_repr == str(bob)
        assert log_entry.action_flag == CHANGE

    def test_log_started__permission_denied(self, eve_client, bob):
        assert eve_client.post(self.ACQUIRE_URL, {"user_pk": bob.pk}).status_code == 403
        assert LogEntry.objects.count() == 0


class TestHijackLogEntryInline:
    ACQUIRE_URL = reverse_lazy("hijack:acquire")
    RELEASE_URL = reverse_lazy("hijack:release")

    def test_get_queryset__hijack_entries(self, admin_client, admin_user, bob):
        client = Client()
        client.force_login(admin_user)
        assert client.post(self.ACQUIRE_URL, {"user_pk": bob.pk}).status_code == 302
        assert client.post(self.RELEASE_URL).status_code == 302
        LogEntry.objects.log_actions(admin_user.pk, [bob], CHANGE, "Changed")

        response = admin_client.get(
            reverse("admin:test_app_customuser_change", args=[bob.pk])
        )
        assert response.status_code == 200
        assert "Hijack log entries" in response.content.decode()

        inline_formsets = [
            inline
            for inline in response.context["inline_admin_formsets"]
            if inline.opts.model is LogEntry
        ]
        assert len(inline_formsets) == 1
        inline = inline_formsets[0]
        assert inline.opts.fields == ("user", "action_time")
        assert inline.opts.can_delete is False
        assert inline.has_add_permission is False
        assert 'class="form-row  empty-form"' not in response.content.decode()
        assert len(inline.formset.forms) == 2
        assert {form.instance.change_message for form in inline.formset.forms} == {
            HijackLogEntry.STARTED,
            HijackLogEntry.ENDED,
        }


class TestHijackUserAdminMixin:
    def test_import__deprecation_warning(self):
        with pytest.warns(DeprecationWarning, match="next major release"):
            assert hijack_admin.HijackUserAdminMixin is HijackUserAdminMixin

    def test_get_inlines__related_model(self, admin_client, bob):
        post = Post.objects.create(author=bob)
        response = admin_client.get(
            reverse("admin:test_app_post_change", args=[post.pk])
        )
        assert response.status_code == 200
        assert "Hijack log entries" not in response.content.decode()

    def test_user_admin(self, admin_client):
        url = reverse("admin:test_app_customuser_changelist")
        response = admin_client.get(url)
        assert response.status_code == 200
        assert b"data-hijack-user" in response.content

    @pytest.fixture
    def no_user_admin(self):
        custom_user_admin = admin.site._registry.pop(CustomUser)
        yield
        admin.site._registry[CustomUser] = custom_user_admin

    @pytest.fixture
    def custom_hijack_user_admin(self):
        CustomUserAdmin = admin.site._registry.pop(CustomUser)
        HijackAdmin = type(UserAdmin.__name__, (HijackUserAdminMixin, UserAdmin), {})
        HijackAdmin.__module__ = UserAdmin.__module__
        admin.site.register(CustomUser, HijackAdmin)
        yield
        admin.site.unregister(CustomUser)
        admin.site._registry[CustomUser] = CustomUserAdmin

    def test_user_admin__unregistered(self, no_user_admin, admin_client):
        with pytest.warns(UserWarning, match="CustomUser is not registered"):
            HijackAdminConfig.ready(None)

    def test_user_admin__custom_subclass(
        self, custom_hijack_user_admin, admin_client, caplog
    ):
        with caplog.at_level(logging.DEBUG):
            HijackAdminConfig.ready(None)
        assert (
            "UserModelAdmin already is a subclass of HijackUserAdminMixin."
            in caplog.text
        )

    def test_related_user(self, admin_client, admin_user):
        url = reverse("admin:test_app_post_changelist")
        Post.objects.create(author=admin_user)
        response = admin_client.get(url)
        assert response.status_code == 200
        assert b"impersonate admin" in response.content

    def test_get_hijack_success_url__obj_absolute_url(self, rf):
        obj = Post()
        obj.get_absolute_url = MagicMock(return_value="/path/to/obj/")
        admin = HijackUserAdminMixin()
        assert admin.get_hijack_success_url(None, obj) == "/path/to/obj/"

    def test_get_hijack_success_url__obj_no_absolute_url(self, rf):
        obj = Post()
        admin = HijackUserAdminMixin()
        assert admin.get_hijack_success_url(None, obj) == "/accounts/profile/"

    def test_get_hijack_success_url__hijack_success_url(self, rf):
        obj = Post()
        obj.get_absolute_url = MagicMock(return_value="/path/to/obj/")
        admin = HijackUserAdminMixin()
        admin.hijack_success_url = "/custom/success/path/"
        assert admin.get_hijack_success_url(None, obj) == "/custom/success/path/"
