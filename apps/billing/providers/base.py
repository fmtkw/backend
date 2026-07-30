from abc import ABC, abstractmethod
from typing import Any


class PaymentProvider(ABC):
    """Common interface so membership does not depend on a specific gateway."""

    @abstractmethod
    def create_charge(self, *, amount_cents: int, description: str, metadata: dict[str, Any]) -> dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def parse_webhook(self, *, headers: dict[str, str], body: bytes) -> dict[str, Any]:
        raise NotImplementedError
