import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from alembic import context  # noqa: E402
import models  # noqa: E402

with models.engine.connect() as conn:
    context.configure(connection=conn, target_metadata=models.Base.metadata, render_as_batch=True)
    with context.begin_transaction():
        context.run_migrations()
