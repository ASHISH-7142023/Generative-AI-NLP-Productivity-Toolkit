"""Pydantic request and response schemas for all API endpoints."""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator


class ResumeStyle(str, Enum):
    CONCISE = "concise"
    STANDARD = "standard"
    DETAILED = "detailed"


class InterviewDifficulty(str, Enum):
    BEGINNER = "Beginner"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"


class MeetingSummaryStyle(str, Enum):
    CONCISE = "concise"
    STANDARD = "standard"
    ACTION_FOCUSED = "action-focused"


# ----------------- Requests -----------------

class EDARequest(BaseModel):
    dataset_description: str = Field(
        ...,
        min_length=3,
        max_length=10000,
        description="Description of dataset and its columns/structure",
    )
    filename: Optional[str] = Field(
        default="dataset.csv",
        max_length=255,
        description="Optional CSV filename or path to load",
    )
    analysis_goals: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="Optional specific goals such as missing value checks, distributions, or outliers",
    )
    eda_mode: Optional[str] = Field(
        default="comprehensive",
        max_length=64,
        description="Statistical profiling preset: comprehensive, outlier_analysis, correlation_profiling, or missing_value_audit",
    )
    temperature: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Optional sampling temperature override between 0.0 and 1.0",
    )

    @field_validator("dataset_description")
    @classmethod
    def validate_non_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Dataset description cannot be empty or whitespace only.")
        return v.strip()


class VisualizationRequest(BaseModel):
    dataset_description: str = Field(
        ...,
        min_length=3,
        max_length=10000,
        description="Description of the dataset columns and values to plot",
    )
    dataframe_name: Optional[str] = Field(
        default="df",
        max_length=64,
        description="DataFrame variable name (e.g. df)",
    )
    visualization_goal: Optional[str] = Field(
        default=None,
        max_length=2000,
        description="Specific chart types or relationships to visualize",
    )
    columns: Optional[str] = Field(
        default=None,
        max_length=1000,
        description="Optional comma-separated list of column names",
    )
    temperature: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Optional sampling temperature override between 0.0 and 1.0",
    )

    @field_validator("dataset_description")
    @classmethod
    def validate_non_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Dataset description cannot be empty or whitespace only.")
        return v.strip()


class ResumeRequest(BaseModel):
    experience: str = Field(
        ...,
        min_length=10,
        max_length=10000,
        description="Paragraph describing experience, skills, projects, and education",
    )
    target_role: Optional[str] = Field(
        default=None,
        max_length=128,
        description="Target job title or role",
    )
    style: Optional[ResumeStyle] = Field(
        default=ResumeStyle.STANDARD,
        description="Resume formatting style: concise, standard, or detailed",
    )
    temperature: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Optional sampling temperature override between 0.0 and 1.0",
    )

    @field_validator("experience")
    @classmethod
    def validate_non_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Experience paragraph cannot be empty or whitespace only.")
        return v.strip()


class InterviewQuestionRequest(BaseModel):
    language: str = Field(
        ...,
        min_length=1,
        max_length=64,
        description="Target programming language (e.g., Python, Java, C++, Go, SQL)",
    )
    difficulty: InterviewDifficulty = Field(
        default=InterviewDifficulty.INTERMEDIATE,
        description="Difficulty level: Beginner, Intermediate, or Advanced",
    )
    count: int = Field(
        default=5,
        ge=1,
        le=30,
        description="Number of questions to generate (1 to 30)",
    )
    topic: Optional[str] = Field(
        default=None,
        max_length=256,
        description="Optional technical topic (e.g. OOP, Concurrency, Algorithms)",
    )
    include_answers: Optional[bool] = Field(
        default=True,
        description="Whether to include suggested answers, hints, or solution outlines",
    )
    temperature: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Optional sampling temperature override between 0.0 and 1.0",
    )

    @field_validator("language")
    @classmethod
    def validate_non_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Programming language cannot be empty or whitespace only.")
        return v.strip()


class MeetingSummaryRequest(BaseModel):
    notes: str = Field(
        ...,
        min_length=5,
        max_length=10000,
        description="Raw meeting notes transcript or bullet points",
    )
    style: Optional[MeetingSummaryStyle] = Field(
        default=MeetingSummaryStyle.STANDARD,
        description="Summary depth: concise, standard, or action-focused",
    )
    temperature: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Optional sampling temperature override between 0.0 and 1.0",
    )

    @field_validator("notes")
    @classmethod
    def validate_non_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Meeting notes cannot be empty or whitespace only.")
        return v.strip()


# ----------------- Responses -----------------

class HealthResponse(BaseModel):
    status: str = "ok"
    service: str = "nlp-productivity-toolkit"
    version: str = "1.0.0"
    model_configured: str
    openai_key_configured: bool = False
    environment: str = "development"
    cache_status: str = "operational"


class CacheStatsResponse(BaseModel):
    size: int = 0
    max_size: int = 500
    hits: int = 0
    misses: int = 0
    hit_ratio_percent: float = 0.0


class CacheClearResponse(BaseModel):
    status: str = "ok"
    cleared_entries: int = 0


class SystemMetricsResponse(BaseModel):
    status: str = "ok"
    service: str = "nlp-productivity-toolkit"
    version: str = "1.0.0"
    uptime_seconds: float
    python_version: str
    configured_model: str
    active_endpoints: int
    cache: Optional[CacheStatsResponse] = None


class UsageMetadata(BaseModel):
    estimated_tokens: Optional[int] = None
    prompt_tokens: Optional[int] = None
    completion_tokens: Optional[int] = None
    estimated_cost_usd: Optional[float] = None
    character_count: int = 0
    cached: bool = False


class CoverLetterRequest(BaseModel):
    experience_text: str = Field(
        ...,
        min_length=10,
        max_length=10000,
        description="Candidate background, key accomplishments, and skill narrative",
    )
    job_description: str = Field(
        ...,
        min_length=10,
        max_length=10000,
        description="Target job description and requirements to tailor for",
    )
    company_name: Optional[str] = Field(
        default="Hiring Team",
        max_length=120,
        description="Target company or employer name",
    )
    tone: Optional[str] = Field(
        default="professional",
        max_length=50,
        description="Tone: professional, enthusiastic, executive, or technical",
    )
    temperature: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Optional sampling temperature override",
    )

    @field_validator("experience_text", "job_description")
    @classmethod
    def validate_non_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Field cannot be empty or whitespace only.")
        return v.strip()


class FeatureResponse(BaseModel):
    success: bool = True
    feature: str
    result: str
    usage: Optional[UsageMetadata] = None


class ErrorDetail(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail
