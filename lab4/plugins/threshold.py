from base import BasePlugin

class ThresholdPlugin(BasePlugin):
    def initialize(self, config):
        self.limit = {
            "cpu": 30.0, # Đơn vị: %
            "memory": 50.0, # Đơn vị: %
            "disk read": 1000.0, # Đơn vị: KB/s
            "disk write": 1000.0, # Đơn vị: KB/s
            "net in": 500.0, # Đơn vị: KB/s
            "net out": 500.0 # Đơn vị: KB/s
        }
        print(f"[ThresholdPlugin] Chỉ gửi dữ liệu khi đạt ngưỡng")

    def run(self, data):
        filtered_data = {}
        
        for metric, value in data.items():
            if metric in self.limit and value >= self.limit[metric]:
                filtered_data[metric] = value
            else:
                print(f"  -> Bỏ qua {metric}={value} vì thấp hơn ngưỡng")
        
        if not filtered_data:
            return None
            
        return filtered_data

    def finalize(self):
        print("[ThresholdPlugin] đã dừng.")