from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    model_validator,
)


# Shared validation configuration
class CurriculumModel(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )


# Individual learning topic
class CurriculumTopic(CurriculumModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)

    category: Literal["technical", "mindset"]

    learning_objectives: str = Field(min_length=1)
    assessment_criteria: str = Field(min_length=1)
    practical_application: str = Field(min_length=1)


# Practical engineering project
class CurriculumProject(CurriculumModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    purpose: str = Field(min_length=1)

    technical_requirements: str = Field(min_length=1)
    acceptance_criteria: str = Field(min_length=1)

    technology_stack: list[str] = Field(min_length=1)


# Individual curriculum level
class CurriculumLevel(CurriculumModel):
    title: str = Field(min_length=1, max_length=255)
    description: str = Field(min_length=1)
    learning_objectives: str = Field(min_length=1)

    topics: list[CurriculumTopic] = Field(min_length=2)
    project: CurriculumProject

    # Validate educational requirements
    @model_validator(mode="after")
    def validate_topics(self):
        categories = {
            topic.category for topic in self.topics
        }

        if "mindset" not in categories:
            raise ValueError(
                "Every level requires a mindset topic."
            )

        if "technical" not in categories:
            raise ValueError(
                "Every level requires a technical topic."
            )

        titles = [
            topic.title.casefold()
            for topic in self.topics
        ]

        if len(titles) != len(set(titles)):
            raise ValueError(
                "Duplicate topics within a level."
            )

        return self


# Complete generated curriculum
class GeneratedCurriculum(CurriculumModel):
    title: str = Field(min_length=1, max_length=255)
    overview: str = Field(min_length=1)

    levels: list[CurriculumLevel] = Field(min_length=1)

    # Prevent duplicate practical projects
    @model_validator(mode="after")
    def validate_projects(self):
        titles = [
            level.project.title.casefold()
            for level in self.levels
        ]

        if len(titles) != len(set(titles)):
            raise ValueError(
                "Curriculum contains duplicate project titles."
            )

        return self