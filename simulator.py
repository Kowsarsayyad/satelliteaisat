
import pandas as pd, time, threading
from pathlib import Path
class CSVSimulator:
    def __init__(self, csv_path, interval=2):
        self.csv_path = Path(csv_path); self.interval=interval
        self.df = pd.read_csv(self.csv_path, parse_dates=['timestamp'])
        self.index=1; self.lock=threading.Lock(); self.running=False
    def start(self):
        self.running=True; threading.Thread(target=self._run, daemon=True).start()
    def _run(self):
        while self.running and self.index<=len(self.df):
            time.sleep(self.interval)
            with self.lock: self.index+=1
    def stop(self):
        self.running=False
    def current(self):
        with self.lock:
            return self.df.iloc[:max(1, min(self.index, len(self.df)))].copy()
