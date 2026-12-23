from pydantic import BaseModel, Field, HttpUrl, ConfigDict


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=200)
    base_url: HttpUrl
    openapi_spec: dict


class ProjectResponse(BaseModel):
    id: int
    name: str
    base_url: str
    openapi_spec: dict

    model_config = ConfigDict(from_attributes=True)