from __future__ import annotations

from typing import Any

from pydantic import Field

from ._models import MetadataRequest

# ListTablesRequest.UNLIMITED_PAGE_SIZE_VALUE in the Athena Query Federation SDK.
_UNLIMITED_PAGE_SIZE = -1
_TABLE_NAMES = ("customers", "organizations", "people")
_CONTINUATIONS = {str(index): index for index in range(1, len(_TABLE_NAMES))}


class Argument(MetadataRequest):
    schema_name: str
    next_token: str | None = None
    page_size: int | None = Field(default=None, ge=_UNLIMITED_PAGE_SIZE)


def handler(arg_: dict[str, Any]) -> dict[str, Any]:
    arg = Argument.model_validate(arg_)

    start = 0
    if arg.next_token:
        if arg.next_token not in _CONTINUATIONS:
            raise ValueError("Invalid nextToken for ListTablesRequest")
        start = _CONTINUATIONS[arg.next_token]
    stop = (
        min(start + arg.page_size, len(_TABLE_NAMES))
        if arg.page_size and arg.page_size > 0
        else len(_TABLE_NAMES)
    )

    return {
        "@type": "ListTablesResponse",
        "tables": [
            {"schemaName": arg.schema_name, "tableName": table_name}
            for table_name in _TABLE_NAMES[start:stop]
        ],
        "catalogName": arg.catalog_name,
        "nextToken": str(stop) if stop < len(_TABLE_NAMES) else None,
    }
