from threat_detector import ThreatDetector

detector = ThreatDetector(["192.168.1.105", "10.0.0.66", "172.16.0.99"])
detector.process_log("data/sample_logs.csv")
detector.report()