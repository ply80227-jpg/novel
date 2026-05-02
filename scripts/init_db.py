import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.db.base import Base
from app.db.session import engine
from app.db.models import chapter, knowledge_novel, llm_profile, memory, model_setting, outline, project, run_log


def main() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    main()
