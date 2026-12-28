"""Decorator Pattern implementation for logging repository operations (OCP)."""

from functools import wraps
import inspect
import logging
import time
from typing import Any, Generic, TypeVar

TRepo = TypeVar("TRepo")


class LoggingRepositoryDecorator(Generic[TRepo]):
    """Wraps any sync or async repository interface to log method calls and execution time."""

    def __init__(
        self,
        repository: TRepo,
        logger: logging.Logger | None = None,
    ) -> None:
        self._repository = repository
        self._logger = logger or logging.getLogger(
            f"{__name__}.{type(repository).__name__}"
        )

    @property
    def wrapped_repository(self) -> TRepo:
        """Return the underlying wrapped repository instance."""
        return self._repository

    def __getattr__(self, name: str) -> Any:
        attr = getattr(self._repository, name)
        if not callable(attr):
            return attr

        repo_name = type(self._repository).__name__

        if inspect.iscoroutinefunction(attr):

            @wraps(attr)
            async def _logged_async_call(*args: Any, **kwargs: Any) -> Any:
                start = time.perf_counter()
                try:
                    result = await attr(*args, **kwargs)
                except Exception as exc:
                    elapsed_ms = (time.perf_counter() - start) * 1000
                    self._logger.error(
                        "%s.%s failed after %.2f ms: %s",
                        repo_name,
                        name,
                        elapsed_ms,
                        exc,
                    )
                    raise

                elapsed_ms = (time.perf_counter() - start) * 1000
                self._logger.info(
                    "%s.%s completed in %.2f ms",
                    repo_name,
                    name,
                    elapsed_ms,
                )
                return result

            return _logged_async_call

        @wraps(attr)
        def _logged_call(*args: Any, **kwargs: Any) -> Any:
            start = time.perf_counter()
            try:
                result = attr(*args, **kwargs)
            except Exception as exc:
                elapsed_ms = (time.perf_counter() - start) * 1000
                self._logger.error(
                    "%s.%s failed after %.2f ms: %s",
                    repo_name,
                    name,
                    elapsed_ms,
                    exc,
                )
                raise

            elapsed_ms = (time.perf_counter() - start) * 1000
            self._logger.info(
                "%s.%s completed in %.2f ms",
                repo_name,
                name,
                elapsed_ms,
            )
            return result

        return _logged_call
