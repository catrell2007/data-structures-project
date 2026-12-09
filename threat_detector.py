import csv
from hash_table import HashTable
from alert_queue import AlertQueue

# Min-heap: lower number = more urgent
SEVERITY_PRIORITY = {"CRITICAL": 1, "HIGH": 2, "MEDIUM": 3, "LOW": 4}


class ThreatDetector:
    def __init__(self, blacklisted_ips):
        self.blacklist = HashTable()
        self.alerts = AlertQueue()
        self.total = 0          # rows processed
        self.blocked = 0        # rows from blacklisted IPs

        # Load every bad IP into the hash table
        for ip in blacklisted_ips:
            self.blacklist.insert(ip, "BLOCKED")

    def is_blacklisted(self, ip):
        # Your get() returns None for missing keys
        return self.blacklist.get(ip) is not None

    def process_log(self, filepath):
        with open(filepath, newline="") as f:
            reader = csv.DictReader(f)    # each row is a dict: row["source_ip"], ...
            for row in reader:
                self.total += 1
                ip = row["source_ip"]

                if self.is_blacklisted(ip):
                    self.blocked += 1
                    priority = SEVERITY_PRIORITY[row["severity"]]
                    message = f"{row['timestamp']}  {ip} -> port {row['port']}  [{row['severity']}]"
                    self.alerts.push(priority, message)

    def report(self):
        # Pop alerts until the queue is empty, most urgent first
        print(f"Processed {self.total} log entries, {self.blocked} from blacklisted IPs\n")
        while not self.alerts.is_empty():
            priority, message = self.alerts.pop()
            print(message)