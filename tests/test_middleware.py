from unittest.mock import MagicMock

import pytest
from django.contrib.auth import (
    BACKEND_SESSION_KEY,
    HASH_SESSION_KEY,
    SESSION_KEY,
    get_user_model,
)
from django.contrib.auth.middleware import AuthenticationMiddleware
from django.contrib.sessions.backends.file import SessionStore
from django.contrib.sessions.middleware import SessionMiddleware
from django.http import HttpResponse, JsonResponse
from django.utils.functional import SimpleLazyObject, empty

from hijack import middleware


class TestHijackRemoteUserMiddleware:
    middleware = middleware.HijackUserMiddleware(lambda x: None)

    def test_process_request__session_not_accessed(self, rf, bob):
        request = rf.get("/")
        request.user = bob
        request.session = SessionStore()
        self.middleware.process_request(request)
        assert not request.session.accessed

    def test_process_request__hijacked(self, rf, bob, alice):
        request = rf.get("/")
        request.user = bob
        request.session = SessionStore()
        request.session["hijack_history"] = [str(alice.pk)]
        self.middleware.process_request(request)
        assert request.user.is_hijacked

    def test_process_request__not_hijacked(self, rf, bob):
        request = rf.get("/")
        request.user = bob
        request.session = SessionStore("some_session_key")
        self.middleware.process_request(request)
        assert not request.user.is_hijacked

    def test_process_request__remote_user__hijacked(self, rf, bob, alice):
        request = rf.get("/")
        request.user = bob
        request.META["REMOTE_USER"] = "eve"
        request.session = SessionStore()
        request.session["hijack_history"] = [str(alice.pk)]
        self.middleware.process_request(request)
        assert request.user.is_hijacked
        assert request.META["REMOTE_USER"] == "bob"

    def test_process_request__remote_user__not_hijacked(self, rf, bob):
        request = rf.get("/")
        request.user = bob
        request.META["REMOTE_USER"] = "eve"
        request.session = SessionStore("some_session_key")
        self.middleware.process_request(request)
        assert not request.user.is_hijacked
        assert request.META["REMOTE_USER"] == "eve"

    def test_process_request__refreshes_user_after_cache_reset(self, rf, bob):
        request = rf.get("/")
        SessionMiddleware(lambda request: None).process_request(request)
        AuthenticationMiddleware(lambda request: None).process_request(request)
        self.middleware.process_request(request)

        assert not request.user.is_authenticated

        request.session[SESSION_KEY] = str(bob.pk)
        request.session[BACKEND_SESSION_KEY] = (
            "django.contrib.auth.backends.ModelBackend"
        )
        request.session[HASH_SESSION_KEY] = bob.get_session_auth_hash()

        # Match allauth's cache reset without adding it as a test dependency.
        for attr in ["_cached_user", "_acached_user"]:
            if hasattr(request, attr):
                delattr(request, attr)
        if isinstance(request.user, SimpleLazyObject):
            request.user._wrapped = empty

        assert request.user.is_authenticated
        assert request.user.pk == bob.pk

    def test_process_response__session_not_accessed(self, rf, monkeypatch, bob):
        request = rf.get("/")
        request.user = bob
        request.session = SessionStore()
        response = HttpResponse("")
        assert self.middleware.process_response(request, response) is response
        assert not request.session.accessed

    def test_process_response__does_not_load_user(self, rf):
        request = rf.get("/")
        calls = []
        request.user = SimpleLazyObject(lambda: calls.append(True))
        request.session = SessionStore("some_session_key")
        request.session.accessed = True
        response = HttpResponse("")
        assert self.middleware.process_response(request, response) is response
        assert calls == []

    def test_process_response__hijacked_without_loaded_user(self, rf, monkeypatch):
        request = rf.get("/")
        request.user = SimpleLazyObject(get_user_model())
        request.session = SessionStore("some_session_key")
        request.session.accessed = True
        request.session["hijack_history"] = ["1"]
        render_to_string = MagicMock(return_value="HIJACKED")
        monkeypatch.setattr("hijack.middleware.render_to_string", render_to_string)
        response = HttpResponse(b"<body></body>")
        assert self.middleware.process_response(request, response) is response
        render_to_string.assert_called_once_with(
            "hijack/notification.html",
            {"request": request},
            request=request,
        )
        assert request.user._wrapped is empty

    def test_process_response__html(self, rf, monkeypatch):
        request = rf.get("/")
        request.session = SessionStore("some_session_key")
        request.session.accessed = True
        request.session["hijack_history"] = ["1"]
        request.META["CSRF_COOKIE"] = "123456"
        render_to_string = MagicMock()
        response = HttpResponse("")
        monkeypatch.setattr("hijack.middleware.render_to_string", render_to_string)
        assert self.middleware.process_response(request, response) is response
        render_to_string.assert_called_once_with(
            "hijack/notification.html",
            {"request": request},
            request=request,
        )

    def test_process_response__non_html(self, rf, monkeypatch):
        request = rf.get("/")
        request.session = SessionStore("some_session_key")
        request.session.accessed = True
        request.session["hijack_history"] = ["1"]
        render_to_string = MagicMock()
        response = JsonResponse({})
        monkeypatch.setattr("hijack.middleware.render_to_string", render_to_string)
        assert self.middleware.process_response(request, response) is response
        render_to_string.assert_not_called()

    @pytest.mark.parametrize(
        "content_type",
        [
            "Text/HTML; charset=utf-8",
            "text/html ; charset=utf-8",
            "application/XHTML+XML; charset=utf-8",
        ],
    )
    def test_process_response__html_content_type_case_and_spacing(
        self, rf, monkeypatch, content_type
    ):
        request = rf.get("/")
        request.session = SessionStore("some_session_key")
        request.session.accessed = True
        request.session["hijack_history"] = ["1"]
        render_to_string = MagicMock(return_value="HIJACKED")
        monkeypatch.setattr("hijack.middleware.render_to_string", render_to_string)
        response = HttpResponse(b"<body></body>", content_type=content_type)
        assert self.middleware.process_response(request, response) is response
        assert response.content == b"<body>HIJACKED</body>"

    def test_process_response__content_encoding(self, rf, monkeypatch):
        request = rf.get("/")
        request.session = SessionStore("some_session_key")
        request.session.accessed = True
        request.session["hijack_history"] = ["1"]
        render_to_string = MagicMock()
        monkeypatch.setattr("hijack.middleware.render_to_string", render_to_string)
        response = HttpResponse(b"\x8b\xff</body>")
        response["Content-Encoding"] = "br"
        assert self.middleware.process_response(request, response) is response
        render_to_string.assert_not_called()
        assert response.content == b"\x8b\xff</body>"

    def test_process_response__empty_content_encoding(self, rf, monkeypatch):
        request = rf.get("/")
        request.session = SessionStore("some_session_key")
        request.session.accessed = True
        request.session["hijack_history"] = ["1"]
        render_to_string = MagicMock(return_value="HIJACKED")
        monkeypatch.setattr("hijack.middleware.render_to_string", render_to_string)
        response = HttpResponse(b"<body></body>")
        response["Content-Encoding"] = ""
        assert self.middleware.process_response(request, response) is response
        assert response.content == b"<body>HIJACKED</body>"

    def test_process_response__content_length(self, rf, monkeypatch):
        request = rf.get("/")
        request.session = SessionStore("some_session_key")
        request.session.accessed = True
        request.session["hijack_history"] = ["1"]
        request.META["CSRF_COOKIE"] = "123456"
        render_to_string = MagicMock()
        render_to_string.return_value = "HIJACKED"
        response = HttpResponse(b"<body></body>")
        response["Content-Length"] = "13"
        monkeypatch.setattr("hijack.middleware.render_to_string", render_to_string)
        assert self.middleware.process_response(request, response) is response
        render_to_string.assert_called_once_with(
            "hijack/notification.html",
            {"request": request},
            request=request,
        )
        assert response["Content-Length"] == "21"
        assert response.content == b"<body>HIJACKED</body>"

    def test_process_response__insert_before__is_none(self, rf, settings, monkeypatch):
        settings.HIJACK_INSERT_BEFORE = None
        request = rf.get("/")
        request.session = SessionStore("some_session_key")
        request.session.accessed = True
        request.session["hijack_history"] = ["1"]
        request.META["CSRF_COOKIE"] = "123456"
        render_to_string = MagicMock()
        monkeypatch.setattr("hijack.middleware.render_to_string", render_to_string)
        response = HttpResponse(b"<body></body>")
        assert self.middleware.process_response(request, response) is response
        render_to_string.assert_not_called()
        assert response.content == b"<body></body>"

    def test_process_response__no_vary_on_user(self, rf, monkeypatch):
        request = rf.get("/")
        request.session = SessionStore("some_session_key")
        request.META["CSRF_COOKIE"] = "123456"
        render_to_string = MagicMock()
        response = HttpResponse("")
        monkeypatch.setattr("hijack.middleware.render_to_string", render_to_string)
        assert self.middleware.process_response(request, response) is response
        # the session was not accessed, not need to vary on it
        render_to_string.assert_not_called()
        assert not request.session.accessed
