from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

engine = create_engine("postgresql://postgres:U!=#0U47bh,N@localhost:5432/postgres")

SessionLocal = sessionmaker(bind=engine)
