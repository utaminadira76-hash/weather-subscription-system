import pika, json, os, logging

logger = logging.getLogger(__name__)

def publish_weather_updated(location_id: str, location: dict, data: dict):
    try:
        connection = pika.BlockingConnection(pika.URLParameters(os.getenv("RABBITMQ_URL")))
        channel = connection.channel()
        channel.exchange_declare(exchange="weather.events", exchange_type="topic", durable=True)
        channel.basic_publish(
            exchange="weather.events",
            routing_key="weather.updated",
            body=json.dumps({
                "location_id": location_id.lower(),
                "location": location,
                "current": data.get("current", {}),
                "updated_at": data.get("current", {}).get("time"),
            }),
            properties=pika.BasicProperties(content_type="application/json", delivery_mode=2),
        )
        connection.close()
        logger.info("weather.updated published", extra={"location_id": location_id})
    except Exception as e:
        logger.error("failed to publish weather.updated: %s", e)