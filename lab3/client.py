import time
import json
import socket
import threading
import grpc
import etcd3
import random 
from concurrent import futures

import monitoring_pb2
import monitoring_pb2_grpc
import collector

ETCD_HOST = 'etcd-0'
ETCD_PORT = 2379
SERVER_ADDRESS = 'master:50051'
HOSTNAME = socket.gethostname()

config_lock = threading.Lock()
current_config = {
    "interval": 20.0,
    "metrics": ["cpu", "memory"]
}

etcd = etcd3.client(host=ETCD_HOST, port=ETCD_PORT)

def run_heartbeat():
    heartbeat_key = f"/monitor/heartbeat/{HOSTNAME}"
    print(f"[*] Heartbeat start: {heartbeat_key}")
    lease = etcd.lease(5)
    
    while True:
        try:
            etcd.put(heartbeat_key, "alive", lease=lease)
            lease.refresh()
            time.sleep(2.5)
        except Exception as e:
            print(f"[!] Heartbeat error: {e}")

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
            except Exception as e:
                print(f"[Config] Lỗi cập nhật: {e}")

def generate_requests():
    while True:
        with config_lock:
            interval = current_config["interval"]
            metrics_list = current_config["metrics"]
            
        data_points = collector.collect_data(metrics_list)
        for dp in data_points:
            print(f"Sending: {dp['metric']} = {dp['value']}")
            yield monitoring_pb2.MetricMessage(
                timestamp=dp['timestamp'],
                hostname=dp['hostname'],
                metric=dp['metric'],
                value=dp['value']
            )
        time.sleep(interval) 

def run():
    threading.Thread(target=run_heartbeat, daemon=True).start()
    threading.Thread(target=watch_config, daemon=True).start()
    
    with grpc.insecure_channel(SERVER_ADDRESS) as channel:
        stub = monitoring_pb2_grpc.MonitorServiceStub(channel)
        
        try:
            responses = stub.StreamMetrics(generate_requests())
            
            for response in responses:
                print(f"Received command from server: {response.action}")
                
        except grpc.RpcError as e:
            print(f"RPC Failed: {e}")
        except KeyboardInterrupt:
            print("Client stopped")

if __name__ == '__main__':
    run()