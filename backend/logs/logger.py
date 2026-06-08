import logging
import os

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/chatbot.log",
    level=logging.INFO,
    format="%(asctime)s | %(message)s"
)

def log_interaction(role, query, response):
    logging.info(
        f"ROLE={role} | QUERY={query} | RESPONSE={response}"
    )