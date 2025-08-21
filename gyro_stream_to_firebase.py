import json, time
from datetime import datetime, timezone
import serial, serial.tools.list_ports
import firebase_admin
from firebase_admin import credentials, db

SERVICE_ACCOUNT = r"gyro-7d4c3-firebase-adminsdk-fbsvc-84728d2251.json"
DATABASE_URL    = "https://gyro-7d4c3-default-rtdb.firebaseio.com/"
DEVICE_ID       = "nano33-01"
SENSOR_ID       = "gyro1"
BAUD            = 115200

def pick_port():
    ports = list(serial.tools.list_ports.comports())
    if not ports:
        raise SystemExit("No serial ports found.")
    for p in ports:
        if "Arduino" in (p.description or "") or "ttyACM" in p.device:
            return p.device
    return ports[0].device

def init_firebase():
    if not firebase_admin._apps:
        cred = credentials.Certificate(SERVICE_ACCOUNT)
        firebase_admin.initialize_app(cred, {"databaseURL": DATABASE_URL})

def push_reading(gx, gy, gz, t_dev_ms):
    ts = datetime.now(timezone.utc)
    yyyy, mm, dd = ts.strftime("%Y %m %d").split()
    epoch_ms = int(ts.timestamp() * 1000)
    path = f"readings/{DEVICE_ID}/{SENSOR_ID}/{yyyy}/{mm}/{dd}/{epoch_ms}"
    payload = {
        "device_id": DEVICE_ID,
        "sensor_id": SENSOR_ID,
        "sensor_type": "LSM6DS3",
        "ts": epoch_ms,
        "ts_iso": ts.replace(microsecond=0).isoformat(),
        "values": {"gx": round(gx, 3), "gy": round(gy, 3), "gz": round(gz, 3)},
        "units": {"gx": "dps", "gy": "dps", "gz": "dps"},
        "meta": {"t_dev_ms": int(t_dev_ms)},
        "v": 1,
    }
    db.reference(path).set(payload)

def main():
    init_firebase()
    port = pick_port()
    with serial.Serial(port, BAUD, timeout=2) as ser:
        print("Listening on", port)
        try:
            while True:
                line = ser.readline().decode(errors="ignore").strip()
                if not line or line.startswith("hdr"):
                    continue
                if line.startswith("GYRO"):
                    try:
                        _, t_ms, gx, gy, gz = line.split(",")
                        push_reading(float(gx), float(gy), float(gz), int(t_ms))
                        print("OK:", line)
                    except Exception as e:
                        print("PARSE_ERR:", line, e)
        except KeyboardInterrupt:
            print("\nStopped.")

if __name__ == "__main__":
    main()
