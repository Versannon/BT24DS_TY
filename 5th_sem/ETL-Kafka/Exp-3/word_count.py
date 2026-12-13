from kafka import KafkaConsumer, KafkaProducer
from collections import Counter
import re

# Connect to Kafka input topic
consumer = KafkaConsumer(
    "word-input",
    bootstrap_servers=[
        "localhost:29092",
        "localhost:39092",
        "localhost:49092"
    ],
    auto_offset_reset="earliest",
    group_id="word-count-group",
    value_deserializer=lambda x: x.decode("utf-8")
)

# Connect to Kafka output topic
producer = KafkaProducer(
    bootstrap_servers=[
        "localhost:29092",
        "localhost:39092",
        "localhost:49092"
    ],
    value_serializer=lambda x: x.encode("utf-8")
)

# Store word frequencies
word_counts = Counter()

print("Word Count Application Running... Waiting for messages.")

try:
    for message in consumer:
        text = message.value
        words = re.findall(r"\b\w+\b", text.lower())

        for word in words:
            word_counts[word] += 1
            result = f"{word}: {word_counts[word]}"
            producer.send("word-counts", result)
            print(f"Sent: {result}")

        producer.flush()

except KeyboardInterrupt:
    print("\nStopping...")
finally:
    consumer.close()
    producer.close()
