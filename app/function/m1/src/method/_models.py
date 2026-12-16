from typing import Any

from pydantic import BaseModel, ConfigDict, Field
from pydantic.alias_generators import to_camel


class AthenaModel(BaseModel):
    model_config = ConfigDict(alias_generator=to_camel, hide_input_in_errors=True)


class MetadataRequest(AthenaModel):
    type_: str = Field(alias="@type")
    identity: dict[str, Any]
    query_id: str
    catalog_name: str


class TableName(AthenaModel):
    schema_name: str
    table_name: str
