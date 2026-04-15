from db.base import Base
from db.session import engine

# Import models so SQLAlchemy knows them
from db.models.portal import Portal
from db.models.job import JobPosting


def main():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Tables created successfully.")


if __name__ == "__main__":
    main()