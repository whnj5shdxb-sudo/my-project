from flask import Blueprint, request, render_template, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from services.message_service import message_service
from services.user_service import user_service
from services.whatsapp_service import whatsapp_service

main = Blueprint("main", __name__)


@main.route("/")
def index():
    return render_template("index.html")


@main.route("/dashboard")
@login_required
def dashboard():
    contacts = user_service.get_user_contacts(current_user.id, limit=10)
    return render_template("dashboard.html", contacts=contacts)


@main.route("/contacts")
@login_required
def contacts():
    page = request.args.get("page", 1, type=int)
    per_page = 20
    offset = (page - 1) * per_page
    contacts = user_service.get_user_contacts(current_user.id, per_page, offset)
    total_contacts = len(user_service.get_user_contacts(current_user.id))
    return render_template("contacts.html", contacts=contacts, page=page, per_page=per_page, total_contacts=total_contacts)


@main.route("/contacts/add", methods=["GET", "POST"])
@login_required
def add_contact():
    if request.method == "POST":
        name = request.form.get("name")
        phone_number = request.form.get("phone_number")
        email = request.form.get("email")
        tags = request.form.get("tags")
        contact = user_service.add_contact(current_user.id, name, phone_number, email, tags)
        if contact:
            flash("联系人添加成功！", "success")
            return redirect(url_for("main.contacts"))
        else:
            flash("添加联系人失败", "error")
    return render_template("add_contact.html")


@main.route("/messages")
@login_required
def messages():
    return render_template("messages.html")


@main.route("/messages/send", methods=["GET", "POST"])
@login_required
def send_message():
    if request.method == "POST":
        contact_id = request.form.get("contact_id", type=int)
        content = request.form.get("content")
        message_type = request.form.get("message_type", "text")
        message = message_service.send_immediate_message(current_user.id, contact_id, content, message_type)
        if message:
            flash("消息发送成功！", "success")
        else:
            flash("消息发送失败", "error")
        return redirect(url_for("main.messages"))
    contacts = user_service.get_user_contacts(current_user.id)
    return render_template("send_message.html", contacts=contacts)


@main.route("/campaigns")
@login_required
def campaigns():
    campaigns = []
    return render_template("campaigns.html", campaigns=campaigns)


@main.route("/campaigns/create", methods=["GET", "POST"])
@login_required
def create_campaign():
    if request.method == "POST":
        name = request.form.get("name")
        description = request.form.get("description")
        message_template = request.form.get("message_template")
        campaign = message_service.create_campaign(current_user.id, name, description, message_template)
        if campaign:
            flash("营销活动创建成功！", "success")
            return redirect(url_for("main.campaigns"))
        else:
            flash("创建营销活动失败", "error")
    return render_template("create_campaign.html")


@main.route("/webhook", methods=["POST"])
def webhook():
    data = request.get_json()
    if request.args.get("hub.verify_token") == "your_verify_token":
        return request.args.get("hub.challenge")
    result = whatsapp_service.handle_webhook(data)
    return jsonify(result)

