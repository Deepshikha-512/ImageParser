from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar


F = TypeVar("F", bound=Callable[..., Any])


def transactional(func: F) -> F:
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        try:
            result = func(self, *args, **kwargs)
            self.session.commit()
            return result
        except Exception:
            self.session.rollback()
            raise

    return wrapper  # type: ignore[return-value]
