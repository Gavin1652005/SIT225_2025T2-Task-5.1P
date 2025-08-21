import pandas as pd
import matplotlib.pyplot as plt

CSV = "gyro_readings.csv"
df = pd.read_csv(CSV, parse_dates=["ts_iso"])
df = df.sort_values("ts_iso")

plt.figure()
plt.plot(df["ts_iso"], df["gx"])
plt.xlabel("Time"); plt.ylabel("gx (dps)"); plt.title("Gyro X over time")
plt.tight_layout(); plt.show()

plt.figure()
plt.plot(df["ts_iso"], df["gy"])
plt.xlabel("Time"); plt.ylabel("gy (dps)"); plt.title("Gyro Y over time")
plt.tight_layout(); plt.show()

plt.figure()
plt.plot(df["ts_iso"], df["gz"])
plt.xlabel("Time"); plt.ylabel("gz (dps)"); plt.title("Gyro Z over time")
plt.tight_layout(); plt.show()

plt.figure()
plt.plot(df["ts_iso"], df["gx"], label="gx")
plt.plot(df["ts_iso"], df["gy"], label="gy")
plt.plot(df["ts_iso"], df["gz"], label="gz")
plt.xlabel("Time"); plt.ylabel("dps"); plt.title("Gyro X/Y/Z")
plt.legend()
plt.tight_layout(); plt.show()
