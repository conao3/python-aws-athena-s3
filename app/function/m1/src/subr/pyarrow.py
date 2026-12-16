import base64
from typing import Any


def encode_object(pya_obj: Any) -> str:
    """Encode a PyArrow schema or record batch for the Athena wire response.

    PyArrow's IPC message starts with a four-byte continuation marker.
    Keep the legacy framing used by the connector: start with the metadata
    length immediately after the marker.
    """
    return base64.b64encode(pya_obj.serialize().slice(4)).decode("ascii")
