from pathlib import Path
from alembic import command
from alembic.config import Config
from sqlalchemy import inspect
from models import Base, engine, migrate_schema


def init_db():
    """Fresh database: run Alembic migrations. Database from before Alembic: bring it up to date once, then stamp it."""
    cfg = Config(); cfg.set_main_option("script_location", str(Path(__file__).parent / "alembic"))
    insp = inspect(engine)
    if insp.has_table("students") and not insp.has_table("alembic_version"):
        Base.metadata.create_all(engine); migrate_schema(engine, Base)
        command.stamp(cfg, "head")
    else:
        command.upgrade(cfg, "head")
