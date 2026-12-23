import logging

from hijack import signals


class TestLogHijackStarted:
    def test_log_hijack_started__info_log(self, admin_user, bob, caplog):
        with caplog.at_level(logging.INFO):
            signals.hijack_started.send(
                sender=None,
                hijacker=admin_user,
                hijacked=bob,
            )

        assert caplog.records[0].name == "hijack"
        assert caplog.records[0].message == f"{admin_user} hijacked {bob}"


class TestLogHijackEnded:
    def test_log_hijack_ended__info_log(self, admin_user, bob, caplog):
        with caplog.at_level(logging.INFO):
            signals.hijack_ended.send(
                sender=None,
                hijacker=admin_user,
                hijacked=bob,
            )

        assert caplog.records[0].name == "hijack"
        assert caplog.records[0].message == f"{admin_user} released {bob}"
