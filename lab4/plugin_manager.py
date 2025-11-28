# plugin_manager.py
import importlib
import sys

class PluginManager:
    def __init__(self):
        self.plugins = [] 

    def load_plugins(self, plugin_paths):
        self.plugins = []
        print(f"[PluginManager] Đang nạp các plugins: {plugin_paths}")
        
        for path in plugin_paths:
            try:
                # Ví dụ: "plugins.deduplicate" và "DeduplicatePlugin"
                module_name, class_name = path.rsplit('.', 1)
                
                if module_name in sys.modules:
                    module = importlib.reload(sys.modules[module_name])
                else:
                    module = importlib.import_module(module_name)
                
                plugin_class = getattr(module, class_name)
                
                instance = plugin_class()
                instance.initialize({})
                
                self.plugins.append(instance)
                print(f"  -> Đã nạp thành công: {class_name}")
                
            except Exception as e:
                print(f"  -> LỖI nạp plugin {path}: {e}")

    def process(self, data):
        current_data = data
        for plugin in self.plugins:
            if current_data is None:
                return None
            
            current_data = plugin.run(current_data)
            
        return current_data

    def cleanup(self):
        for plugin in self.plugins:
            plugin.finalize()