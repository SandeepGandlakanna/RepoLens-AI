from pydantic import BaseModel, Field, HttpUrl


class RepositoryRequest(BaseModel):

    repo_url: HttpUrl
    question: str = Field(min_length=1)


class RepositoryResponse(BaseModel):

    repository: str
    answer: str