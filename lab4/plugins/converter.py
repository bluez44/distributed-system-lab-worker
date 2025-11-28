from base import BasePlugin

class ConverterPlugin(BasePlugin):
    def initialize(self, config):
        print("[Converter] Chuyển đổi bytes -> MB")

    def run(self, data):
        converted_data = {}
        for metric, value in data.items():
            if metric in ["disk read", "disk write", "net in", "net out"]:
                converted_data[metric] = value / 1024.0 
            else:
                converted_data[metric] = value
        return converted_data

    def finalize(self):
        print("[Converter] đã dừng.")