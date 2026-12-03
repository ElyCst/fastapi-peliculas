import os
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy.pool import NullPool


sqliteName = 'movies.sqlite'
base_dir = os.path.dirname(os.path.realpath(__file__))
datebaseUrl = os.environ.get('DATABASE_URL') or f"sqlite:///{os.path.join(base_dir, sqliteName)}"


if datebaseUrl.startswith('postgres://'):
    datebaseUrl = datebaseUrl.replace('postgres://', 'postgresql+psycopg://', 1)
elif datebaseUrl.startswith('postgresql://'):
    datebaseUrl = datebaseUrl.replace('postgresql://', 'postgresql+psycopg://', 1)

if datebaseUrl.startswith('postgresql'):
    engine = create_engine(
        datebaseUrl,
        poolclass=NullPool,
        connect_args={'connect_timeout': 15},
    )
else:
    engine = create_engine(datebaseUrl, connect_args={'check_same_thread': False})

Session = sessionmaker(bind=engine)


Base = declarative_base()
