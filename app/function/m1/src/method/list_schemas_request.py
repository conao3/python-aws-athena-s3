from __future__ import annotations

from typing import Any

from ._models import MetadataRequest


class Argument(MetadataRequest):
    pass


def handler(arg_: dict[str, Any]) -> dict[str, Any]:
    arg = Argument.model_validate(arg_)

    return {
        "@type": "ListSchemasResponse",
        "catalogName": arg.catalog_name,
        "schemas": [
            "s3",
        ],
    }
