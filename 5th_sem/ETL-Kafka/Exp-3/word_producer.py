from kafka import KafkaProducer

producer = KafkaProducer(
    bootstrap_servers=[
        "localhost:29092",
        "localhost:39092",
        "localhost:49092"
    ],
    value_serializer=lambda x: x.encode("utf-8")
)

print("Word Count Producer Started")
print("Enter a sentence. Type exit to stop.")

try:
    while True:
        message = input("Enter message: ")

        if message.lower() == "exit":
            break

        producer.send("word-input", message)
        producer.flush()

        print("Message sent to Kafka!")

finally:
    producer.close()
