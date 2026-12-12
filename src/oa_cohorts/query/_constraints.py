from collections.abc import Mapping

import sqlalchemy as sa

from ..core.enums import DescribedEnum


def policy_constraints(
    prefix: str,
    policies: Mapping[str, type[DescribedEnum]],
) -> tuple[sa.CheckConstraint, ...]:
    return tuple(
        sa.CheckConstraint(
            str(sa.column(field).in_(choices.values()).compile(compile_kwargs={"literal_binds": True})),
            name=f"{prefix}_{field}",
        )
        for field, choices in policies.items()
    )
