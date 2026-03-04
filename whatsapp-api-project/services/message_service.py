from datetime import datetime
from typing import List, Dict, Optional
import logging
from models import Message, Campaign, CampaignContact, Contact, db
from services.whatsapp_service import whatsapp_service


class MessageService:
    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def send_immediate_message(self, user_id: int, contact_id: int, content: str, message_type: str = "text") -> Optional[Message]:
        try:
            contact = Contact.query.get(contact_id)
            if not contact:
                self.logger.error("contact not found")
                return None
            if message_type == "text":
                result = whatsapp_service.send_text_message(contact.phone_number, content)
            elif message_type.startswith("template"):
                result = whatsapp_service.send_template_message(contact.phone_number, content)
            else:
                self.logger.error(f"unsupported message type: {message_type}")
                return None
            if "error" in result:
                status = "failed"
                whatsapp_message_id = None
            else:
                status = "sent"
                whatsapp_message_id = result.get("messages", [{}])[0].get("id")
            message = Message(
                content=content,
                message_type=message_type,
                status=status,
                whatsapp_message_id=whatsapp_message_id,
                sent_at=datetime.utcnow() if status == "sent" else None,
                user_id=user_id,
                contact_id=contact_id,
            )
            db.session.add(message)
            db.session.commit()
            self.logger.info(f"sent message to {contact.phone_number}")
            return message
        except Exception as e:
            db.session.rollback()
            self.logger.error(f"send_immediate_message error: {e}")
            return None

    def create_campaign(self, user_id: int, name: str, description: str, message_template: str) -> Optional[Campaign]:
        try:
            campaign = Campaign(name=name, description=description, message_template=message_template, user_id=user_id)
            db.session.add(campaign)
            db.session.commit()
            self.logger.info(f"create_campaign: {name}")
            return campaign
        except Exception as e:
            db.session.rollback()
            self.logger.error(f"create_campaign error: {e}")
            return None

    def add_contacts_to_campaign(self, campaign_id: int, contact_ids: List[int]) -> bool:
        try:
            campaign = Campaign.query.get(campaign_id)
            if not campaign:
                self.logger.error("campaign not found")
                return False
            for contact_id in contact_ids:
                campaign_contact = CampaignContact(campaign_id=campaign_id, contact_id=contact_id, status="pending")
                db.session.add(campaign_contact)
            db.session.commit()
            self.logger.info(f"add_contacts_to_campaign: {len(contact_ids)} contacts")
            return True
        except Exception as e:
            db.session.rollback()
            self.logger.error(f"add_contacts_to_campaign error: {e}")
            return False

    def send_campaign_messages(self, campaign_id: int) -> Dict:
        try:
            campaign = Campaign.query.get(campaign_id)
            if not campaign:
                return {"error": "Campaign not found"}
            pending_contacts = CampaignContact.query.filter_by(campaign_id=campaign_id, status="pending").all()
            sent_count = 0
            failed_count = 0
            for campaign_contact in pending_contacts:
                contact = campaign_contact.contact
                if not contact:
                    continue
                result = whatsapp_service.send_template_message(contact.phone_number, campaign.message_template)
                if "error" in result:
                    campaign_contact.status = "failed"
                    failed_count += 1
                else:
                    campaign_contact.status = "sent"
                    campaign_contact.whatsapp_message_id = result.get("messages", [{}])[0].get("id")
                    campaign_contact.sent_at = datetime.utcnow()
                    sent_count += 1
            campaign.sent_count += sent_count
            campaign.failed_count += failed_count
            campaign.status = "completed" if failed_count == 0 else "partial"
            db.session.commit()
            self.logger.info(f"send_campaign_messages: {sent_count} sent, {failed_count} failed")
            return {"sent_count": sent_count, "failed_count": failed_count, "total_contacts": len(pending_contacts)}
        except Exception as e:
            db.session.rollback()
            self.logger.error(f"send_campaign_messages error: {e}")
            return {"error": str(e)}

    def get_campaign_analytics(self, campaign_id: int) -> Dict:
        try:
            campaign = Campaign.query.get(campaign_id)
            if not campaign:
                return {"error": "Campaign not found"}
            stats = db.session.query(CampaignContact.status, db.func.count(CampaignContact.id)).filter_by(campaign_id=campaign_id).group_by(CampaignContact.status).all()
            status_counts = {status: count for status, count in stats}
            return {
                "campaign_id": campaign.id,
                "name": campaign.name,
                "status": campaign.status,
                "total_contacts": sum(status_counts.values()),
                "sent_count": status_counts.get("sent", 0),
                "delivered_count": status_counts.get("delivered", 0),
                "read_count": status_counts.get("read", 0),
                "failed_count": status_counts.get("failed", 0),
                "pending_count": status_counts.get("pending", 0),
            }
        except Exception as e:
            self.logger.error(f"get_campaign_analytics error: {e}")
            return {"error": str(e)}


message_service = MessageService()

