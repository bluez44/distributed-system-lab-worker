from base import BasePlugin
from collections import deque

class AveragePlugin(BasePlugin):
    def initialize(self, config):
        self.history = {} 
        self.window_size = 3
        print(f"[MovingAvg] Tính trung bình ({self.window_size} mẫu)")

    def run(self, data):
        averaged_data = {}
        
        for metric, value in data.items():
            if metric not in self.history:
                self.history[metric] = deque(maxlen=self.window_size)
            
            self.history[metric].append(value)
            
            avg_val = sum(self.history[metric]) / len(self.history[metric])
            averaged_data[metric] = round(avg_val, 2)
            
        return averaged_data

    def finalize(self):
        print("[MovingAvg] đã dừng.")