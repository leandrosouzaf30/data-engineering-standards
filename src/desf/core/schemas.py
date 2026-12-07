from pydantic import BaseModel, ConfigDict


class StrictBaseModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class FrameworkConfig(StrictBaseModel):
    name: str
    version: str


class ProjectConfig(StrictBaseModel):
    required_files: list[str]
    required_directories: list[str]


class QualityConfig(StrictBaseModel):
    required_tools: list[str]


class ArchitectureConfig(StrictBaseModel):
    require_modular_structure: bool
    require_separation_of_concerns: bool


class SecurityConfig(StrictBaseModel):
    prohibit_hardcoded_credentials: bool
    require_environment_configuration: bool


class DocumentationConfig(StrictBaseModel):
    required_files: list[str]


class StandardsConfig(StrictBaseModel):
    framework: FrameworkConfig
    project: ProjectConfig
    quality: QualityConfig
    architecture: ArchitectureConfig
    security: SecurityConfig
    documentation: DocumentationConfig