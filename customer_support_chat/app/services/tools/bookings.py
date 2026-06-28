from customer_support_chat.app.core.settings import get_settings
from langchain_core.tools import tool
import sqlite3
from typing import List, Dict

settings = get_settings()
db = settings.SQLITE_DB_PATH


@tool
def fetch_user_bookings() -> Dict[str, List[Dict]]:
    """Fetch all current bookings including hotels, car rentals, excursions, and flights."""
    conn = sqlite3.connect(db)
    cursor = conn.cursor()

    result = {}

    # 已预订的酒店
    cursor.execute(
        "SELECT id, name, location, price_tier, checkin_date, checkout_date "
        "FROM hotels WHERE booked = 1"
    )
    columns = [desc[0] for desc in cursor.description]
    result["hotels"] = [dict(zip(columns, row)) for row in cursor.fetchall()]

    # 已预订的租车
    cursor.execute(
        "SELECT id, name, location, price_tier, start_date, end_date "
        "FROM car_rentals WHERE booked = 1"
    )
    columns = [desc[0] for desc in cursor.description]
    result["car_rentals"] = [dict(zip(columns, row)) for row in cursor.fetchall()]

    # 已预订的行程
    cursor.execute(
        "SELECT id, name, location, details "
        "FROM trip_recommendations WHERE booked = 1"
    )
    columns = [desc[0] for desc in cursor.description]
    result["excursions"] = [dict(zip(columns, row)) for row in cursor.fetchall()]

    # 用户的航班
    cursor.execute(
        "SELECT t.ticket_no, f.flight_no, f.departure_airport, f.arrival_airport, "
        "f.scheduled_departure, f.scheduled_arrival "
        "FROM tickets t "
        "JOIN ticket_flights tf ON t.ticket_no = tf.ticket_no "
        "JOIN flights f ON tf.flight_id = f.flight_id "
        "WHERE t.passenger_id = ?",
        ("5102 899977",)
    )
    columns = [desc[0] for desc in cursor.description]
    result["flights"] = [dict(zip(columns, row)) for row in cursor.fetchall()]

    conn.close()

    # 统计
    total = sum(len(v) for v in result.values())
    result["summary"] = {
        "total_bookings": total,
        "hotels_count": len(result["hotels"]),
        "car_rentals_count": len(result["car_rentals"]),
        "excursions_count": len(result["excursions"]),
        "flights_count": len(result["flights"]),
    }

    return result