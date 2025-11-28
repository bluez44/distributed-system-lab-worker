import time
import json
import socket
import threading
import subprocess
import grpc
import etcd3
import sys
import datetime

import monitoring_pb2
import monitoring_pb2_grpc
from plugin_manager import PluginManager
import collector

ETCD_HOST = 'etcd-0'
ETCD_PORT = 2379
GRPC_SERVER = 'master:50051'
HOSTNAME = socket.gethostname()

config_lock = threading.Lock()

current_config = {
    "interval": 5.0,
    "metrics": ["cpu", "memory", "disk read", "disk write", "net in", "net out"],
    "plugins": []
}

plugin_manager = PluginManager()

try:
    etcd = etcd3.client(host=ETCD_HOST, port=ETCD_PORT)
except Exception as e:
    print(f"Lỗi kết nối etcd: {e}")
    sys.exit(1)

def watch_config():
    config_key = f"/monitor/config/{HOSTNAME}"
    print(f"[Config] Đang theo dõi key: {config_key}")
    
    events_iterator, cancel = etcd.watch(config_key)
    
    for event in events_iterator:
        if isinstance(event, etcd3.events.PutEvent):
            try:
                json_str = event.value.decode('utf-8')
                new_conf = json.loads(json_str)
                print(f"\n[Config] Nhận cấu hình mới: {new_conf}")
                
                with config_lock:
                    if "interval" in new_conf: 
                        current_config["interval"] = float(new_conf["interval"])
                    if "metrics" in new_conf: 
                        current_config["metrics"] = new_conf["metrics"]
                    
                    if "plugins" in new_conf:
                        current_config["plugins"] = new_conf["plugins"]
                        plugin_manager.load_plugins(current_config["plugins"])
                        
            except Exception as e:
                print(f"[Config] Lỗi cập nhật: {e}")

def run_heartbeat():
    heartbeat_key = f"/monitor/heartbeat/{HOSTNAME}"
    lease = etcd.lease(5)
    while True:
        try:
            etcd.put(heartbeat_key, "alive", lease=lease)
            lease.refresh()
            time.sleep(2.5)
        except: pass

def generate_metrics():
    while True:
        with config_lock:
            interval = current_config["interval"]
            metrics_list = list(current_config["metrics"]) 
        raw_data = collector.collect_data(metrics_list)
        timestamp = time.time()
        currentDateTime = datetime.datetime.fromtimestamp(timestamp)
        strTimestamp = str(timestamp)
        
        processed_data = plugin_manager.process(raw_data)
        
        if processed_data is None:
            print(f"[{currentDateTime}] Dữ liệu bị Plugin chặn (không thay đổi).")
        else:
            print(f"[{currentDateTime}] Đang gửi: {processed_data}")
            for metric_name, value in processed_data.items():
                yield monitoring_pb2.MetricMessage(
                    timestamp=strTimestamp,
                    hostname=HOSTNAME,
                    metric=metric_name,
                    value=value
                )

        time.sleep(interval)

def run():
    threading.Thread(target=watch_config, daemon=True).start()
    threading.Thread(target=run_heartbeat, daemon=True).start()

    print(f"[Config] Cấu hình ban đầu: {current_config}")

    print(f"[Agent] Kết nối tới Server {GRPC_SERVER}...")
    with grpc.insecure_channel(GRPC_SERVER) as channel:
        stub = monitoring_pb2_grpc.MonitorServiceStub(channel)
        try:
            responses = stub.StreamMetrics(generate_metrics())
            
            for resp in responses:
                print(f"[Server Command] {resp.action}")
                
        except grpc.RpcError as e:
            print(f"[Agent] Mất kết nối gRPC: {e}")
        except KeyboardInterrupt:
            print("[Agent] Dừng chương trình.")
            plugin_manager.cleanup()

if __name__ == '__main__':
    run()