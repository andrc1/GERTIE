import logging
from .still_capture import main

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        logging.info("Shutting down slave service...")
    except Exception as e:
        logging.error(f"Unexpected error in slave service: {e}")
