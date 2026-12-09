import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

# Connect to database
conn = sqlite3.connect("weather_data.db")

# Fetch weather data
query = """
SELECT c.city_name, w.temperature,
       w.humidity, w.wind_speed, w.recorded_at
FROM weather_data w
JOIN cities c ON w.city_id = c.city_id
"""

df = pd.read_sql_query(query, conn)
conn.close()

# Graph 1: Temperature
plt.figure(figsize=(8, 5))
plt.plot(df["recorded_at"], df["temperature"], marker="o")
plt.title("Historical Temperature Analysis")
plt.xlabel("Recorded Time")
plt.ylabel("Temperature (°C)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("temperature_analysis.png")
plt.show()

# Graph 2: Humidity
plt.figure(figsize=(8, 5))
plt.bar(df["recorded_at"], df["humidity"])
plt.title("Historical Humidity Analysis")
plt.xlabel("Recorded Time")
plt.ylabel("Humidity (%)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("humidity_analysis.png")
plt.show()

# Graph 3: Wind Speed
plt.figure(figsize=(8, 5))
plt.plot(df["recorded_at"], df["wind_speed"], marker="o")
plt.title("Historical Wind Speed Analysis")
plt.xlabel("Recorded Time")
plt.ylabel("Wind Speed (m/s)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("wind_speed_analysis.png")
plt.show()

print("All 3 weather graphs generated successfully!")