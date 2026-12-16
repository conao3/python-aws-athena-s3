from typing import Any

from aws_lambda_powertools.utilities.typing import LambdaContext

from .. import method


def handler(event: Any, context: LambdaContext) -> dict[str, Any]:
    return method.handler(event)
