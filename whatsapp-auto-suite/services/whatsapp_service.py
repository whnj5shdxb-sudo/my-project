class WhatsAppService:
  def send_message(self, to: str, content: str):
    return {"status": "queued", "to": to, "message": content}
