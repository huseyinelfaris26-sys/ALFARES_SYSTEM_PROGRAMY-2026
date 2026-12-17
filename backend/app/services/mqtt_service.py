import json
import logging
from typing import Any

import paho.mqtt.client as mqtt

from app.core.config import settings

logger = logging.getLogger("alfares.mqtt")


class MQTTManager:
    """مدير MQTT متوافق مع paho-mqtt 2.2+ و CallbackAPIVersion.VERSION2."""

    def __init__(self) -> None:
        self._client = mqtt.Client(
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
            client_id="alfares-backend-2026",
            protocol=mqtt.MQTTv311,
        )
        self._client.on_connect = self._on_connect
        self._client.on_message = self._on_message
        self._connected = False

    def _on_connect(
        self,
        client: mqtt.Client,
        userdata: Any,
        flags: mqtt.ConnectFlags,
        reason_code: mqtt.ReasonCode,
        properties: mqtt.Properties | None,
    ) -> None:
        if reason_code.is_failure:
            logger.error("فشل الاتصال بخادم MQTT: %s", reason_code)
            self._connected = False
            return
        self._connected = True
        topic = f"{settings.mqtt_topic_prefix}/+/telemetry"
        client.subscribe(topic, qos=1)
        logger.info("تم الاتصال بخادم MQTT والاشتراك في %s", topic)

    def _on_message(
        self,
        client: mqtt.Client,
        userdata: Any,
        message: mqtt.MQTTMessage,
    ) -> None:
        try:
            payload = json.loads(message.payload.decode("utf-8"))
            logger.info("رسالة IoT من %s: %s", message.topic, payload)
        except Exception as exc:
            logger.warning("تعذر تحليل رسالة MQTT: %s", exc)

    def start(self) -> None:
        self._client.connect_async(settings.mqtt_broker, settings.mqtt_port, keepalive=60)
        self._client.loop_start()

    def stop(self) -> None:
        self._client.loop_stop()
        self._client.disconnect()

    def publish_telemetry(self, device_id: str, data: dict[str, Any]) -> None:
        topic = f"{settings.mqtt_topic_prefix}/{device_id}/command"
        self._client.publish(topic, json.dumps(data, ensure_ascii=False), qos=1)


mqtt_manager = MQTTManager()
