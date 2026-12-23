import warnings

__all__ = ["HijackUserAdminMixin"]


def __getattr__(name):
    if name == "HijackUserAdminMixin":
        warnings.warn(
            "HijackUserAdminMixin from hijack.contrib.admin is deprecated. Use "
            "hijack.contrib.admin.admin.HijackUserAdminMixin instead. It will be "
            "removed in the next major release.",
            DeprecationWarning,
            stacklevel=2,
        )
        from .admin import HijackUserAdminMixin  # noqa: PLC0415

        return HijackUserAdminMixin
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
