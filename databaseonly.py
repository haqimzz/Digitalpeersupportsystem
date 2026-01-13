import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="root",
        database="peer_support_system"
    )

# -
# --
# ---
# ----> FUNCTIONS
# ---
# -- 
# -

def get_user_by_username(username):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM `User` WHERE Username = %s",
        (username,)
    )

    user = cursor.fetchone()
    conn.close()
    return user


def create_user(username, email, password_hash, role):
    conn = get_db_connection()
    cursor = conn.cursor()

    role_table = {
            "student": "Student",
            "prefect": "Prefect",
            "counselor": "Counselor",
            "teacher": "Teacher"
    }

    try:
        cursor.execute(
            """
            INSERT INTO User (Username, Email, EmailVerified, PasswordHash, Role)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (username, email, False, password_hash, role)
        )

        user_id = cursor.lastrowid


        cursor.execute(
            f"INSERT INTO {role_table[role]} ({role_table[role]}ID) VALUES (%s)",
            (user_id,)
        )

        conn.commit()
        return user_id
    
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()


