import pandas as pd
from datetime import datetime, timezone
import firebase_admin
from firebase_admin import credentials, db

SERVICE_ACCOUNT = r"gyro-7d4c3-firebase-adminsdk-fbsvc-84728d2251.json"
DATABASE_URL = "https://gyro-7d4c3-default-rtdb.firebaseio.com/"
DEVICE_ID = "nano33-01"
SENSOR_ID = "gyro1"
OUT_CSV = "gyro_readings.csv"

def init_firebase():
    if not firebase_admin._apps:
        cred = credentials.Certificate(SERVICE_ACCOUNT)
        firebase_admin.initialize_app(cred, {"databaseURL": DATABASE_URL})

def fetch_all():
    ref = db.reference(f"readings/{DEVICE_ID}/{SENSOR_ID}")
    tree = ref.get() or {}
    rows = []
    for yyyy, months in tree.items():
        for mm, days in months.items():
            for dd, samples in days.items():
                for epoch_ms, payload in samples.items():
                    rows.append(payload)
    return rows

def main():
    init_firebase()
    rows = fetch_all()
    df = pd.DataFrame(rows)

    v = pd.json_normalize(df["values"])
    df = pd.concat([df[["ts","ts_iso"]], v], axis=1)

    for col in ["gx","gy","gz"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["gx","gy","gz"]).sort_values("ts")

    df.to_csv(OUT_CSV, index=False)
    print(f"Saved {len(df)} rows to {OUT_CSV}")

if __name__ == "__main__":
    main()
