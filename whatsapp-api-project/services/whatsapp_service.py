import logging
import requests
from config import Config


class WhatsAppService:
    def __init__(self):
        self.base_url = f"https://graph.facebook.com/v18.0/{Config.WHATSAPP_PHONE_NUMBER_ID}"
        self.headers = {
            "Authorization": f"Bearer {Config.WHATSAPP_API_TOKEN}",
            "Content-Type": "application/json",
        }
        self.logger = logging.getLogger(__name__)

    def send_text_message(self, phone_number: str, message: str):
        url = f"{self.base_url}/messages"
        payload = {"messaging_product": "whatsapp", "to": phone_number, "text": {"body": message}}
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"send_text_message error: {e}")
            return {"error": str(e)}

    def send_template_message(self, phone_number: str, template_name: str, language: str = "en", parameters=None):
        url = f"{self.base_url}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "to": phone_number,
            "type": "template",
            "template": {"name": template_name, "language": {"code": language}},
        }
        if parameters:
            payload["template"]["components"] = [{"type": "body", "parameters": parameters}]
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"send_template_message error: {e}")
            return {"error": str(e)}

    def send_media_message(self, phone_number: str, media_type: str, media_id: str, caption: str | None = None):
        url = f"{self.base_url}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "to": phone_number,
            "type": media_type,
            media_type: {"id": media_id},
        }
        if caption:
            payload[media_type]["caption"] = caption
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"send_media_message error: {e}")
            return {"error": str(e)}

    def mark_message_as_read(self, message_id: str):
        url = f"{self.base_url}/messages"
        payload = {"messaging_product": "whatsapp", "status": "read", "message_id": message_id}
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"mark_message_as_read error: {e}")
            return {"error": str(e)}

    def get_message_templates(self):
        url = f"https://graph.facebook.com/v18.0/{Config.WHATSAPP_BUSINESS_ACCOUNT_ID}/message_templates"
        try:
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"get_message_templates error: {e}")
            return {"error": str(e)}

    def create_message_template(self, name: str, category: str, language: str, components):
        url = f"https://graph.facebook.com/v18.0/{Config.WHATSAPP_BUSINESS_ACCOUNT_ID}/message_templates"
        payload = {"name": name, "category": category, "language": language, "components": components}
        try:
            response = requests.post(url, headers=self.headers, json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            self.logger.error(f"create_message_template error: {e}")
            return {"error": str(e)}

    def handle_webhook(self, data):
        try:
            if "entry" in data:
                for entry in data["entry"]:
                    if "changes" in entry:
                        for change in entry["changes"]:
                            if change.get("field") == "messages":
                                return self._handle_message_event(change["value"])
            return {"status": "processed"}
        except Exception as e:
            self.logger.error(f"handle_webhook error: {e}")
            return {"error": str(e)}

    def _handle_message_event(self, value):
        self.logger.info(f"message event: {value}")
        return {"status": "handled"}


whatsapp_service = WhatsAppService()

