
import serial
import pynmea2
import time

GPS_PORT = "/dev/serial0"  
GPS_BAUD = 9600

def init_gps():
    ser = serial.Serial(GPS_PORT, GPS_BAUD, timeout=1)
    print("[GPS] Port opened successfully")
    time.sleep(1)
    return ser

def print_location_info(d):
    print("\n==================== Location Info ====================")
    print(f"Latitude:    {d['lat']}")
    print(f"Longitude:   {d['lon']}")
    print(f"Fix Quality: {d['fix']}")
    print(f"Satellites:  {d['sats']}")
    print(f"Altitude:    {d['alt']} m")
    print(f"Speed:       {d['speed']} km/h")
    print(f"Course:      {d['course']}°")
    print(f"Date:        {d['date']}")
    print(f"Time (UTC):  {d['time']}")
    print("=======================================================\n")

def main():
    gps = init_gps()

    data = {
        "lat": "---",
        "lon": "---",
        "fix": "No Fix",
        "sats": 0,
        "alt": 0,
        "speed": 0,
        "course": 0,
        "date": "---",
        "time": "---"
    }

    while True:
        try:
            line = gps.readline().decode("ascii", errors="replace").strip()

            if not line.startswith(("$GPGGA", "$GNGGA", "$GPRMC", "$GNRMC")):
                continue

            msg = pynmea2.parse(line)

            # ---------- GGA ----------
            if isinstance(msg, pynmea2.types.talker.GGA):
                data["lat"] = f"{msg.latitude:.6f}"
                data["lon"] = f"{msg.longitude:.6f}"
                data["fix"] = "Valid" if msg.gps_qual > 0 else "No Fix"
                data["sats"] = msg.num_sats
                data["alt"] = msg.altitude

            # ---------- RMC ----------
            elif isinstance(msg, pynmea2.types.talker.RMC):
                if msg.status == "A":  # Active
                    data["speed"] = round(float(msg.spd_over_grnd) * 1.852, 2) if msg.spd_over_grnd else 0
                    data["course"] = msg.true_course if msg.true_course else 0
                    data["date"] = msg.datestamp.strftime("%d/%m/%Y")
                    data["time"] = msg.timestamp.strftime("%H:%M:%S")

       
            if data["fix"] == "Valid":
                print_location_info(data)
                time.sleep(1)

        except KeyboardInterrupt:
            gps.close()
            break
        except Exception:
            pass

if __name__ == "__main__":
    main()