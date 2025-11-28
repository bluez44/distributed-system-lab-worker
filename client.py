# inclient.py file
import grpc
import hello_pb2
import hello_pb2_grpc
def unary_example(stub):
    try:
        resp=stub.SayHello(hello_pb2.HelloRequest(name="Vinh"),timeout=2.0)
        print("Unary response:", resp.message)
    except grpc.RpcError as e:
        print("Unaryfailed:", e.code(),e.details())
        
def server_streaming_example(stub):
    try:
        stream=stub.LotsOfReplies(hello_pb2.HelloRequest(name="Binh"),timeout=3.0)
        for msg in stream:
            print("Stream item:", msg.message)
    except grpc.RpcError as e:
        print("Stream failed:", e.code(),e.details())

def main():
    with grpc.insecure_channel("192.168.1.10:50051")as channel:
        stub=hello_pb2_grpc.GreeterStub(channel)
        unary_example(stub)
        server_streaming_example(stub)
        
if __name__ == "__main__":
    main()