from typing import Any

from pydantic import BaseModel, Field

from .example import Example
from .media_type import MediaType
from .parameter_in_type import ParameterInType
from .reference import Reference
from .schema import Schema


class ParameterBase(BaseModel):
    """
    Common fields shared by the Parameter Object and the Header Object:
    https://spec.openapis.org/oas/v3.2.0#parameter-object
    https://spec.openapis.org/oas/v3.2.0#header-object
    """

    description: str | None = None
    required: bool | None = None
    deprecated: bool | None = None
    # Serialization rules for simple scenarios
    style: str | None = None
    explode: bool | None = None
    allowReserved: bool | None = None
    schema_: Schema | Reference | None = Field(default=None, alias="schema")
    example: Any | None = None
    examples: dict[str, Example | Reference] | None = None
    # Serialization rules for more complex scenarios
    content: dict[str, MediaType] | None = None

    model_config = {"extra": "allow", "populate_by_name": True}


class Parameter(ParameterBase):
    """
    https://spec.openapis.org/oas/v3.1.0#parameter-object
    """

    name: str
    in_: ParameterInType = Field(alias="in")
