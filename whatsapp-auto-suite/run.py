from app import create_app
try:
    from app.metrics import setup_metrics
except Exception:
    setup_metrics = None

app = create_app()
if setup_metrics:
    setup_metrics(app)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
