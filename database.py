from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import declarative_base, sessionmaker

DATABASE_URL = "sqlite:///content_intelligence.db"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


class ContentAnalysis(Base):
    __tablename__ = "content_analysis"

    id = Column(Integer, primary_key=True, index=True)

    content = Column(Text)
    platform = Column(String)
    content_type = Column(String)
    topic = Column(String)

    created_at = Column(String)


    hook_score = Column(Integer)
    curiosity_score = Column(Integer)
    emotional_impact_score = Column(Integer)
    retention_score = Column(Integer)
    virality_score = Column(Integer)

    weakness_explanation = Column(Text)


Base.metadata.create_all(bind=engine)