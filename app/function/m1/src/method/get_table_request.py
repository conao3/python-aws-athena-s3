from __future__ import annotations

from typing import Any

import pyarrow

from .. import subr
from ._models import MetadataRequest
from ._models import TableName as ArgumentTable


class Argument(MetadataRequest):
    table_name: ArgumentTable


def handler(arg_: dict[str, Any]) -> dict[str, Any]:
    arg = Argument.model_validate(arg_)

    return {
        "@type": "GetTableResponse",
        "catalogName": arg.catalog_name,
        "tableName": {
            "schemaName": arg.table_name.schema_name,
            "tableName": arg.table_name.table_name,
        },
        "schema": subr.pyarrow.encode_object(
            pyarrow.schema(
                [
                    ("id", pyarrow.string()),
                    ("name", pyarrow.string()),
                ]
            )
        ),
        "partitionColumns": [],
    }
