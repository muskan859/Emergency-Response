import mysql.connector

try:
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password="muskan",
        database="safe_campus"
    )

    cursor = connection.cursor()

    query = """
    INSERT INTO emergency_records
    (emergency_type, location, priority, recommended_action)
    VALUES (%s, %s, %s, %s)
    """

    values = (
        "Fire",
        "LAB",
        "HIGH",
        "Inform campus security immediately"
    )

    cursor.execute(query, values)
    connection.commit()

    print("Emergency record saved successfully!")

    cursor.close()
    connection.close()

except mysql.connector.Error as error:
    print("Error:", error)