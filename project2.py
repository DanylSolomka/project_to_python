import requests
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix
import datetime

# ------------------------------
# 1. ПАРАМЕТРИ (можна змінювати)
# ------------------------------
LATITUDE = 50.45     # Київ
LONGITUDE = 30.52
START_DATE = "2023-01-01"
END_DATE = "2023-06-30"
CSV_FILE = "weather_daily.csv"

# ------------------------------
# 2. ЗАВАНТАЖЕННЯ ДАНИХ
# ------------------------------
def fetch_weather_data(lat, lon, start, end):
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start,
        "end_date": end,
        "daily": [
            "precipitation_sum",
            "rain_sum",
            "temperature_2m_max",
            "temperature_2m_min",
            "windspeed_10m_max"
        ],
        "timezone": "auto"
    }

    response = requests.get(url, params=params)
    data = response.json()

    df = pd.DataFrame(data["daily"])
    return df


print("Завантаження даних...")
df = fetch_weather_data(LATITUDE, LONGITUDE, START_DATE, END_DATE)
df.to_csv(CSV_FILE, index=False)
print(f"Дані збережено у {CSV_FILE}")

# ------------------------------
# 3. ПІДГОТОВКА ДАНИХ
# ------------------------------

# Формуємо цільову змінну
df["rain_label"] = df["precipitation_sum"].apply(lambda x: 1 if x > 0 else 0)

# Видаляємо дату
X = df.drop(columns=["time", "rain_label"])
y = df["rain_label"]

# Train/Test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ------------------------------
# 4. НАВЧАННЯ МОДЕЛІ
# ------------------------------
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

# ------------------------------
# 5. ОЦІНКА ЯКОСТІ
# ------------------------------
y_pred = model.predict(X_test)

print("\n===== МЕТРИКИ МОДЕЛІ =====")
print("Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:")
print(classification_report(y_test, y_pred))
print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred))

# ------------------------------
# 6. ПРОГНОЗ ДЛЯ НАСТУПНОГО ДНЯ
# ------------------------------

# Беремо останній день як приклад
last_day = X.iloc[-1:]
prediction = model.predict(last_day)[0]
probability = model.predict_proba(last_day)[0][1]

print("\n===== ПРОГНОЗ =====")
if prediction == 1:
    print(f"Очікуються опади (ймовірність {probability:.2f})")
else:
    print(f"Опадів не очікується (ймовірність опадів {probability:.2f})")