from pydantic import BaseModel, ConfigDict, Field, field_validator


class StrictBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class FrameworkConfig(StrictBaseModel):
    name: str
    version: str


class ProjectConfig(StrictBaseModel):
    required_files: list[str]
    required_directories: list[str]


class QualityToolConfig(StrictBaseModel):
    name: str = Field(min_length=1)
    command: list[str]

    @field_validator("command")
    @classmethod
    def command_must_not_be_empty(cls, value: list[str]) -> list[str]:
        if not value:
            raise ValueError("command must contain at least one argument")

        if any(not argument for argument in value):
            raise ValueError("command arguments must not be empty")

        return value


class QualityConfig(StrictBaseModel):
    required_tools: list[str]
    tools: list[QualityToolConfig] = Field(default_factory=list)
    timeout_seconds: int = Field(default=120, gt=0)


class ArchitectureConfig(StrictBaseModel):
    require_modular_structure: bool
    require_separation_of_concerns: bool


class SecurityConfig(StrictBaseModel):
    prohibit_hardcoded_credentials: bool
    require_environment_configuration: bool


class DocumentationFileConfig(StrictBaseModel):
    path: str = Field(min_length=1)
    template: str = Field(min_length=1)


class DocumentationConfig(StrictBaseModel):
    required_files: list[str]
    generated_files: list[DocumentationFileConfig] = Field(
        default_factory=list
    )
    compliance_report: str = Field(
        default="docs/compliance-report.md",
        min_length=1,
    )


class StandardsConfig(StrictBaseModel):
    framework: FrameworkConfig
    project: ProjectConfig
    quality: QualityConfig
    architecture: ArchitectureConfig
    security: SecurityConfig
    documentation: DocumentationConfig