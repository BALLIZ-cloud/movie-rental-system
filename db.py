import pyodbc
from contextlib import contextmanager


def connect_db():
    return pyodbc.connect(
        'DRIVER={SQL Server};'
        'SERVER=JERO;'
        'DATABASE=MovieRentalSystem;'
        'trusted_connection=yes;'
    )

def execute(query, params=None, fetch=False):
    try:
        with connect_db() as conn:
            with conn.cursor() as cursor:
                if params:
                    cursor.execute(query, params)
                else:
                    cursor.execute(query)
                if fetch:
                    if cursor.description:
                        columns = [column[0] for column in cursor.description]
                        rows = cursor.fetchall()
                        return [dict(zip(columns, row)) for row in rows]
                    return []
                else:
                    conn.commit()
                    return None
    except pyodbc.Error as e:
        print(f"Database query error: {e}")
        raise