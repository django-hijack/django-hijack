import warnings

__all__ = ["HijackUserAdminMixin"]


def __getattr__(name):
    if name == "HijackUserAdminMixin":
        warnings.warn(
            "Import HijackUserAdminMixin from hijack.contrib.admin.admin instead. "
            "The hijack.contrib.admin export is deprecated and will be removed in the "
            "next major release.",
            DeprecationWarning,
            stacklevel=2,
        )
        from .admin import HijackUserAdminMixin  # noqa: PLC0415

        return HijackUserAdminMixin
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
