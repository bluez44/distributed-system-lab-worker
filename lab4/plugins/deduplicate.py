from base import BasePlugin

class DeduplicatePlugin(BasePlugin):
    def initialize(self, config):
        self.last_data = {}
        print("[Plugin Deduplicate] Đã khởi tạo.")

    def run(self, data):
        if data != self.last_data:
            self.last_data = data 
            return data
        
        print("[Plugin Deduplicate] Dữ liệu trùng, chặn gửi.")
        return None

    def finalize(self):
        print("[Plugin Deduplicate] đã dừng.")