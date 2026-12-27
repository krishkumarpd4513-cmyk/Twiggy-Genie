from backend import model
from backend.database import Base, engine

Base.metadata.create_all(bind=engine)

print("Database created successfully!")

print("\nTables created:")
for table in Base.metadata.sorted_tables:
    print("-", table.name)