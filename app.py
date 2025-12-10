from flask import Flask
import mysql.connector
import os

app = Flask(__name__)

@app.route('/')
def home():
    try:
        # Connect to MySQL using environment variables
        conn = mysql.connector.connect(
            host=os.environ.get("DB_HOST"),
            user=os.environ.get("DB_USER"),
            password=os.environ.get("DB_PASSWORD"),
            database=os.environ.get("DB_NAME")
        )

        cursor = conn.cursor()
        cursor.execute("SELECT message FROM greetings LIMIT 1;")
        result = cursor.fetchone()
        
        # Close the cursor and connection properly
        cursor.close()
        conn.close()

        if result:
            return f"MySQL says: {result[0]}"
        else:
            return "No greetings found in the database."

    except mysql.connector.Error as db_err:
        return f"MySQL Error: {str(db_err)}"
    except Exception as e:
        return f"Error: {str(e)}"

# Run the app on all interfaces at port 5000
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

