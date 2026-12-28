
import sqlite3
import bcrypt

# Database Connection
conn = sqlite3.connect("electricity_bill.db")

conn.execute("PRAGMA foreign_keys = ON")

cursor = conn.cursor()


# Users Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT,
    password_hash TEXT
)
""")

conn.commit()


# Electricity Records Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS electricity_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    previous_bill_amount REAL,
    previous_units REAL,
    current_units REAL,
    ac_usage_hours REAL,
    fan_usage_hours REAL,
    other_appliance_hours REAL,
    num_people INTEGER,
    billing_days INTEGER,
    season TEXT,
    predicted_next_bill REAL,
    FOREIGN KEY (user_id) REFERENCES users(id)
)
""")

conn.commit()
conn.close()


# Registration Function # for signup (new user ke liye) 
def register_user(name, email, password):

    conn = sqlite3.connect("electricity_bill.db")
    cursor = conn.cursor()

    # Check Email
    cursor.execute(
        "SELECT id FROM users WHERE email = ?",
        (email,)
    )

    result = cursor.fetchone()

    if result is not None:
        conn.close()
        return False

    # Password Hash
    hashed_password = bcrypt.hashpw(
        password.encode("utf-8"),
        bcrypt.gensalt()
    )

    # Save User
    cursor.execute(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        (name, email, hashed_password.decode("utf-8"))
    )

    conn.commit()
    conn.close()

    return True

#For login (purane user ko fir se login kar na)
def login_user(email, password):

    conn = sqlite3.connect("electricity_bill.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT id, password_hash FROM users WHERE email = ?",
        (email,)
    )

    result = cursor.fetchone()

    if result is None:
        conn.close()
        return None

    user_id = result[0]
    stored_password = result[1]

    if bcrypt.checkpw(
        password.encode("utf-8"),
        stored_password.encode("utf-8")
    ):
        conn.close()
        return user_id

    else:
        conn.close()
        return False
#User ka Electricity bill ka data save karta he database me  
# Save Electricity Prediction Record
def save_electricity_record(
    user_id,
    previous_bill_amount,
    previous_units,
    current_units,
    ac_usage_hours,
    fan_usage_hours,
    other_appliance_hours,
    num_people,
    billing_days,
    season,
    predicted_next_bill
):

    conn = sqlite3.connect("electricity_bill.db")
    conn.execute("PRAGMA foreign_keys = ON")

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO electricity_records (
            user_id,
            previous_bill_amount,
            previous_units,
            current_units,
            ac_usage_hours,
            fan_usage_hours,
            other_appliance_hours,
            num_people,
            billing_days,
            season,
            predicted_next_bill
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        previous_bill_amount,
        previous_units,
        current_units,
        ac_usage_hours,
        fan_usage_hours,
        other_appliance_hours,
        num_people,
        billing_days,
        season,
        predicted_next_bill
    ))

    conn.commit()
    conn.close()

    return True

#User login karega, to sirf uski predictions dikhenge. Kisi doosre user ki nahi.
# Get Electricity Prediction History
def get_electricity_history(user_id):

    conn = sqlite3.connect("electricity_bill.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            id,
            previous_bill_amount,
            previous_units,
            current_units,
            ac_usage_hours,
            fan_usage_hours,
            other_appliance_hours,
            num_people,
            billing_days,
            season,
            predicted_next_bill
        FROM electricity_records
        WHERE user_id = ?
        ORDER BY id DESC
    """, (user_id,))

    records = cursor.fetchall()

    conn.close()

    history = []

    for record in records:

        history.append({
            "id": record[0],
            "previous_bill_amount": record[1],
            "previous_units": record[2],
            "current_units": record[3],
            "ac_usage_hours": record[4],
            "fan_usage_hours": record[5],
            "other_appliance_hours": record[6],
            "num_people": record[7],
            "billing_days": record[8],
            "season": record[9],
            "predicted_next_bill": record[10]
        })

    return history


# user ka latest to total prediction ka Dashboard Data
def get_dashboard_data(user_id):

    conn = sqlite3.connect("electricity_bill.db")
    cursor = conn.cursor()

    cursor.execute("""
        SELECT COUNT(*), MAX(id)
        FROM electricity_records
        WHERE user_id = ?
    """, (user_id,))

    result = cursor.fetchone()

    conn.close()

    total_predictions = result[0]
    latest_record_id = result[1]

    latest_bill = None

    if latest_record_id is not None:

        conn = sqlite3.connect("electricity_bill.db")
        cursor = conn.cursor()

        cursor.execute("""
            SELECT predicted_next_bill
            FROM electricity_records
            WHERE id = ?
        """, (latest_record_id,))

        latest_bill = cursor.fetchone()[0]

        conn.close()

    return {
        "total_predictions": total_predictions,
        "latest_predicted_bill": latest_bill
    }   