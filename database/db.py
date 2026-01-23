import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

load_dotenv()

DB_URL = (
    f"mysql+pymysql://{os.getenv('DB_USER')}:"
    f"{os.getenv('DB_PASSWORD')}@"
    f"{os.getenv('DB_HOST')}:"
    f"{os.getenv('DB_PORT')}/"
    f"{os.getenv('DB_NAME')}"
)

engine = create_engine(DB_URL, echo=True)
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()

from models.user import User  # noqa
from models.pregnancy import Pregnancy  # noqa
from models.health_log import HealthLog  # noqa
from models.water_log import WaterLog  # noqa
from models.sleep_log import SleepLog  # noqa
from models.symptom_log import SymptomLog  # noqa

#  Create tables if not exists
Base.metadata.create_all(bind=engine)