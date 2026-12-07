from app.db.database import SessionLocal
from app.repositories.analytics_repository import AnalyticsRepository


with SessionLocal() as session:
    for row in AnalyticsRepository(session).explain_alert_count_query():
        print(row)