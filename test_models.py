from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models import Base, Member

# 1. Create a temporary in-memory SQLite database
engine = create_engine("sqlite:///:memory:")

# 2. Build every table registered on Base
Base.metadata.create_all(engine)

# 3. Create a Session class bound to this engine
Session = sessionmaker(bind=engine)
session = Session()

# 4. Create a test member
test_member = Member(
    whatsapp_id="2348012345678",
    group_id="testgroup01",
    name="David Solomon"
)
session.add(test_member)
session.commit()

# 5. Query it back
result = session.query(Member).filter(Member.whatsapp_id == "2348012345678").first()

print("ID:", result.id)
print("Name:", result.name)
print("XP:", result.xp)
print("Level:", result.level)
print("Coins:", result.coins)
print("Is Banned:", result.is_banned)
print("Join Date:", result.join_date)