import logging
from collections.abc import Mapping
from typing import Any

from . import (
    get_table_layout_request,
    get_table_request,
    list_schemas_request,
    list_tables_request,
    ping_request,
)

logger = logging.getLogger(__name__)

mapping = {
    "PingRequest": ping_request.handler,
    "ListSchemasRequest": list_schemas_request.handler,
    "ListTablesRequest": list_tables_request.handler,
    "GetTableRequest": get_table_request.handler,
    "GetTableLayoutRequest": get_table_layout_request.handler,
}


def handler(arg: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(arg, Mapping):
        raise TypeError("Request must be a JSON object")

    type_ = arg.get("@type")
    if type_ is None:
        raise ValueError("Missing required argument: @type")
    if not isinstance(type_, str):
        raise TypeError("@type must be a string")

    fn = mapping.get(type_)
    if fn is None:
        raise ValueError("Unknown type: unsupported @type")

    response = fn(arg)
    logger.info("Handled %s", type_)
    return response
