from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


# Individual educational resource
class LearningResourceRecommendation(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    title: str = Field(min_length=1, max_length=500)

    description: str

    source_name: str = Field(min_length=1, max_length=255)

    resource_url: str = Field(min_length=1, max_length=2048)

    thumbnail_url: str | None

    resource_type: Literal[
        "video",
        "article",
        "documentation",
        "research_paper",
        "book",
    ]

    duration_minutes: int | None = Field(ge=1)

    recommendation_reason: str = Field(min_length=1)

    is_required: bool

    assignment_reason: Literal[
        "curriculum",
        "knowledge_gap",
        "additional_reading",
    ]

    # Validate educational requirements
    @model_validator(mode="after")
    def validate_requirements(self):

        if self.is_required and self.resource_type != "video":
            raise ValueError(
                "Only videos can be required learning resources."
            )

        if (
            self.assignment_reason == "additional_reading"
            and self.is_required
        ):
            raise ValueError(
                "Additional reading must remain optional."
            )

        return self


# Learning assistant's recommendation
class LearningResourceSelection(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    topic_id: int

    selection_reason: str = Field(min_length=1)

    required_video: LearningResourceRecommendation

    additional_resources: list[LearningResourceRecommendation]

    # Validate the complete recommendation
    @model_validator(mode="after")
    def validate_selection(self):

        if self.required_video.resource_type != "video":
            raise ValueError(
                "The primary learning resource must be a video."
            )

        if not self.required_video.is_required:
            raise ValueError(
                "The primary video must be required."
            )

        urls = {self.required_video.resource_url}

        for resource in self.additional_resources:

            if resource.is_required:
                raise ValueError(
                    "Additional resources must remain optional."
                )

            if resource.resource_url in urls:
                raise ValueError(
                    "Duplicate educational resource."
                )

            urls.add(resource.resource_url)

        return self