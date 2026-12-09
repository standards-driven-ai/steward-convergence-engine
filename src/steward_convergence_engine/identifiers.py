"""The identifiers the steward's records carry: a request's or an ask's, a member's, and a steward session's. Each check
returns the value it checked."""

from convergence_engine_kernel.errors import InvalidArgument
from convergence_engine_kernel.identity import uuid_version
from convergence_engine_kernel.messages.compose import IDENTIFIER


def require_identifier(name: str, value: str) -> str:
    """A request's or an ask's identifier: a UUID or a slug, as the kernel's message header takes it."""
    if not IDENTIFIER.match(value):
        raise InvalidArgument(f"the {name} `{value}` is not an identifier (a UUID or a slug)")
    return value


def require_request_uuid(value: str) -> str:
    """A request's identifier as `steward-route open` mints it: a UUID, which names the request's side branch."""
    if uuid_version(value) is None:
        raise InvalidArgument(f"the request `{value}` is not a request's UUID")
    return value


def require_member_uuid(name: str, value: str) -> str:
    """A member_uuid: a version 4 UUID, as the kernel's member records hold it."""
    if uuid_version(value) != 4:
        raise InvalidArgument(f"{name} `{value}` is not a member_uuid (a version 4 UUID)")
    return value


def require_session_uuid(value: str) -> str:
    """A steward session's identifier: the version 4 UUID `steward-route open` minted for it, never a harness's own."""
    if uuid_version(value) != 4:
        raise InvalidArgument(
            f"--session-uuid `{value}` is not a steward session's UUID (a version 4 UUID, as steward-route open prints it)"
        )
    return value
