"""Role-based access control."""
from collections.abc import Callable

from fastapi import Depends, HTTPException, status

from app.core.deps import Principal, get_current_principal


class Role:
    OWNER = "OWNER"
    STAFF = "STAFF"


def require_role(*allowed: str) -> Callable[[Principal], Principal]:
    def dependency(principal: Principal = Depends(get_current_principal)) -> Principal:
        if principal.role not in allowed:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Insufficient role")
        return principal

    return dependency


require_owner = require_role(Role.OWNER)
