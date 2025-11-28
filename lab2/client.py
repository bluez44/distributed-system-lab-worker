import time
import grpc
import monitoring_pb2
import monitoring_pb2_grpc
import collector

SERVER_ADDRESS = 'master:50051'

def generate_requests():
    while True:
        data_points = collector.collect_data()
        for dp in data_points:
            print(f"Sending: {dp['metric']} = {dp['value']}")
            yield monitoring_pb2.MetricMessage(
                timestamp=dp['timestamp'],
                hostname=dp['hostname'],
                metric=dp['metric'],
                value=dp['value']
            )
        time.sleep(10) 

def run():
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