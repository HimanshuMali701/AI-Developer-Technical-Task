from pydantic import BaseModel, Field


class SummarizeRequest(BaseModel):

    text: str 

    min_length: int = Field(default=40, ge=1)

    max_length: int = Field(default=150, ge=1)