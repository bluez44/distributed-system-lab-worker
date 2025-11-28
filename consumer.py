from confluent_kafka import Consumer,KafkaError
 
 # use earliest to fetch all data and latest to fetch new data only
conf= {
     'bootstrap.servers': 'kafka-0:9092,kafka-1:9092', 
     'group.id': 'test-group',
     'auto.offset.reset': 'earliest'
    }
consumer=Consumer(conf)
consumer.subscribe(['test'])
 
try:
    while True:
        msg=consumer.poll(1.0) #timeoutinseconds
        if msg is None:
            continue
        if msg.error():
            print(f"Error:{msg.error()}")
            break
        print(f"Received message: {msg.value().decode('utf-8')}from {msg.topic()}[{msg.partition()}] at offset{msg.offset()}")
except KeyboardInterrupt:
    print("Stoppingconsumer")
finally:
    consumer.close()