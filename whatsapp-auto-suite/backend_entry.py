from app import create_app


def main():
    app = create_app()
    # Production-style server for desktop app: no debug/reloader.
    app.run(host="127.0.0.1", port=5001, debug=False, use_reloader=False)


if __name__ == "__main__":
    main()

