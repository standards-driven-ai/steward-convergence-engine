"""The identifiers the steward's records carry: a request's or an ask's, and a member's."""

from convergence_engine_kernel.errors import InvalidArgument
from convergence_engine_kernel.identity import uuid_version
from convergence_engine_kernel.messages.compose import IDENTIFIER


def require_identifier(name: str, value: str) -> None:
    """A request's or an ask's identifier: a UUID or a slug, as the kernel's message header takes it."""
    if not IDENTIFIER.match(value):
        raise InvalidArgument(f"the {name} `{value}` is not an identifier (a UUID or a slug)")


def require_member_uuid(name: str, value: str) -> str:
    """A member_uuid: a version 4 UUID, as the kernel's member records hold it."""
    if uuid_version(value) != 4:
        raise InvalidArgument(f"{name} `{value}` is not a member_uuid (a version 4 UUID)")
    return value
