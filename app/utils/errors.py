"""Utilities to keep UI handlers from crashing the app."""

from __future__ import annotations

import traceback
from functools import wraps
from typing import TYPE_CHECKING, Any, Callable, TypeVar, cast

if TYPE_CHECKING:
    import flet as ft

Func = TypeVar("Func", bound=Callable[..., Any])


def guard(func: Func) -> Func:
    """Catch errors in Flet event handlers and surface them as a snackbar."""

    @wraps(func)
    def wrapper(self: Any, *args: Any, **kwargs: Any) -> Any:
        try:
            return func(self, *args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            traceback.print_exc()
            page = getattr(self, "page", None)
            if page is not None:
                try:
                    import flet as ft

                    page.open(ft.SnackBar(ft.Text(f"Error: {exc}")))
                except Exception:  # noqa: BLE001
                    pass
            return None

    return cast(Func, wrapper)