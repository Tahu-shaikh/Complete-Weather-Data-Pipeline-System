
#import sqlite3

# Connect to SQLite database
#connection = sqlite3.connect("weather_data.db")

#print("SQLite database connected successfully!")

# Close database connection
#connection.close()

#print("Database connection closed successfully!")

import os
import requests
import sqlite3

from dotenv import load_dotenv
from datetime import datetime, timezone


# LOAD ENVIRONMENT VARIABLES
load_dotenv()

API_KEY = os.getenv("OPENWEATHER_API_KEY")

CITY = "Pune"
COUNTRY = "IN"

URL = "https://api.openweathermap.org/data/2.5/weather"


# DATABASE CONNECTION
def connect_database():

    conn = sqlite3.connect("weather_data.db")
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# API ACTIVITY LOGGING
def log_api_activity(status_code, status, message):

    conn = connect_database()
    cursor = conn.cursor()

    try:

        cursor.execute(
            "SELECT city_id FROM cities WHERE city_name = ?",
            (CITY,)
        )

        result = cursor.fetchone()

        if result is None:
            print("Pune city not found for API logging.")
            return False

        city_id = result[0]

        request_time = datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%d %H:%M:%S.%f")

        cursor.execute("""
            INSERT INTO api_logs
            (city_id, request_time, status_code, status, message)
            VALUES (?, ?, ?, ?, ?)
        """, (
            city_id,
            request_time,
            status_code,
            status,
            message
        ))

        conn.commit()

        print("API activity logged successfully!")
        return True

    except sqlite3.Error as e:

        conn.rollback()
        print("Logging Error:", e)
        return False

    finally:
        conn.close()


# TRANSFORM WEATHER DATA
def transform_weather_data(data):

    transformed_data = {

        "temperature": float(data["main"]["temp"]),

        "feels_like": float(data["main"]["feels_like"]),

        "humidity": int(data["main"]["humidity"]),

        "pressure": int(data["main"]["pressure"]),

        "weather_condition": str(
            data["weather"][0]["description"]
        ).strip(),

        "wind_speed": float(data["wind"]["speed"]),

        # USE ACTUAL COLLECTION TIME
        "recorded_at": datetime.now(
            timezone.utc
        ).strftime("%Y-%m-%d %H:%M:%S.%f")
    }

    return transformed_data


# DATA VALIDATION
def validate_weather_data(data):

    required_fields = [
        "temperature",
        "feels_like",
        "humidity",
        "pressure",
        "weather_condition",
        "wind_speed",
        "recorded_at"
    ]

    # CHECK MISSING VALUES
    for field in required_fields:

        if field not in data or data[field] is None:
            print(f"Validation Failed: Missing {field}")
            return False

    # CHECK VALID RANGES
    if not -80 <= data["temperature"] <= 60:
        print("Invalid temperature")
        return False

    if not -80 <= data["feels_like"] <= 70:
        print("Invalid feels-like temperature")
        return False

    if not 0 <= data["humidity"] <= 100:
        print("Invalid humidity")
        return False

    if not 800 <= data["pressure"] <= 1200:
        print("Invalid pressure")
        return False

    if not data["weather_condition"].strip():
        print("Weather condition is empty")
        return False

    if not 0 <= data["wind_speed"] <= 150:
        print("Invalid wind speed")
        return False

    if not data["recorded_at"].strip():
        print("Recorded time is empty")
        return False

    print("Data validation successful!")

    return True


# LOAD WEATHER DATA INTO SQLITE
def load_weather_data(data):

    conn = connect_database()
    cursor = conn.cursor()

    try:

        # GET PUNE CITY ID
        cursor.execute(
            "SELECT city_id FROM cities WHERE city_name = ?",
            (CITY,)
        )

        result = cursor.fetchone()

        if result is None:
            print("Pune city record not found!")
            return False

        city_id = result[0]

        # INSERT WEATHER DATA
        cursor.execute("""
            INSERT OR IGNORE INTO weather_data
            (city_id, temperature, feels_like, humidity,
             pressure, weather_condition, wind_speed, recorded_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            city_id,
            data["temperature"],
            data["feels_like"],
            data["humidity"],
            data["pressure"],
            data["weather_condition"],
            data["wind_speed"],
            data["recorded_at"]
        ))

        if cursor.rowcount == 1:

            conn.commit()

            print("Weather data inserted successfully!")

            return True

        else:

            conn.rollback()

            print("Duplicate weather record. Not inserted.")

            return False

    except sqlite3.Error as e:

        conn.rollback()

        print("Database Error:", e)

        return False

    finally:
        conn.close()


# COMPLETE ETL PIPELINE
def run_etl_pipeline():

    print("\nStarting Weather ETL Pipeline...")
    print("--------------------------------")

    response = None

    try:

        # STEP 1: EXTRACT
        print("Step 1: Extracting weather data...")

        if not API_KEY:
            print("ERROR: API key missing in .env file.")
            return

        params = {
            "q": f"{CITY},{COUNTRY}",
            "appid": API_KEY,
            "units": "metric"
        }

        response = requests.get(
            URL,
            params=params,
            timeout=15
        )

        response.raise_for_status()

        raw_data = response.json()

        print("Weather data extracted successfully!")

        # LOG SUCCESSFUL API REQUEST
        log_api_activity(
            response.status_code,
            "SUCCESS",
            "Weather fetched successfully"
        )

        # STEP 2: TRANSFORM
        print("\nStep 2: Transforming weather data...")

        clean_data = transform_weather_data(raw_data)

        print("Weather data transformed successfully!")

        # STEP 3: VALIDATE
        print("\nStep 3: Validating weather data...")

        if not validate_weather_data(clean_data):

            print("Pipeline stopped: Invalid weather data.")

            return

        # STEP 4: LOAD
        print("\nStep 4: Loading weather data into SQLite...")

        if not load_weather_data(clean_data):

            print("Pipeline loading was not successful.")

            return

        print("\nETL Pipeline completed successfully!")
        print("--------------------------------")

    except requests.exceptions.RequestException as e:

        print("API Error:", e)

        status_code = (
            response.status_code if response is not None else None
        )

        log_api_activity(
            status_code,
            "FAILED",
            str(e)
        )

    except (KeyError, TypeError, ValueError) as e:

        print("Data Processing Error:", e)


# RUN PIPELINE
if __name__ == "__main__":

    run_etl_pipeline()

