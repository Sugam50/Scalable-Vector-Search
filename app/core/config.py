from pydantic import BaseSettings, Field, validator


class Settings(BaseSettings):
    # Pinecone
    PINECONE_API_KEY: str = Field(..., env="PINECONE_API_KEY")
    PINECONE_ENVIRONMENT: str = Field(..., env="PINECONE_ENV")
    PINECONE_INDEX: str = Field(..., env="PINECONE_INDEX")

    # Embedding provider: "openai" or "sentence-transformers"
    EMBEDDING_PROVIDER: str = Field("openai", env="EMBEDDING_PROVIDER")
    OPENAI_API_KEY: str | None = Field(None, env="OPENAI_API_KEY")
    OPENAI_EMBEDDING_MODEL: str = Field("text-embedding-3-small", env="OPENAI_EMBEDDING_MODEL")

    TRANSFORMER_MODEL: str = Field("sentence-transformers/all-mpnet-base-v2", env="TRANSFORMER_MODEL")

    # Operational
    BATCH_SIZE: int = Field(100, env="BATCH_SIZE")
    BATCH_CONCURRENCY: int = Field(4, env="BATCH_CONCURRENCY")
    DIMENSION: int = Field(768, env="DIMENSION")

    # Optional: Pinecone index metric
    PINECONE_METRIC: str = Field("cosine", env="PINECONE_METRIC")

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @validator("EMBEDDING_PROVIDER")
    def validate_provider(cls, v):
        v = v.lower()
        if v not in {"openai", "sentence-transformers"}:
            raise ValueError("EMBEDDING_PROVIDER must be 'openai' or 'sentence-transformers'")
        return v


settings = Settings()

