import csv
import os
import random
from datetime import datetime, timedelta


def generate_sample_logs(filename="data/sample_logs.csv", num_records=100):
    severities = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]

    # Known blacklisted IPs to guarantee matches in your HashTable
    blacklisted_ips = ["192.168.1.105", "10.0.0.66", "172.16.0.99"]
    normal_ips = [f"192.168.1.{i}" for i in range(1, 50)]

    start_time = datetime.now()

    # Create the folder (e.g. "data/") if it doesn't exist yet
    folder = os.path.dirname(filename)
    if folder:
        os.makedirs(folder, exist_ok=True)

    with open(filename, mode="w", newline="") as file:
        writer = csv.writer(file)

        # Write header
        writer.writerow(["timestamp", "source_ip", "destination_ip", "port", "severity"])

        for i in range(num_records):
            # 20% chance of generating a blacklisted IP for testing
            if random.random() < 0.2:
                src_ip = random.choice(blacklisted_ips)
            else:
                src_ip = random.choice(normal_ips)

            dest_ip = "10.0.0.1"
            port = random.choice([22, 80, 443, 8080, 3389])
            severity = random.choice(severities) if src_ip in blacklisted_ips else "LOW"
            timestamp = (start_time + timedelta(seconds=i * 5)).strftime("%Y-%m-%d %H:%M:%S")

            writer.writerow([timestamp, src_ip, dest_ip, port, severity])

    print(f"Successfully generated {num_records} log entries in '{filename}'!")


if __name__ == "__main__":
    generate_sample_logs()
