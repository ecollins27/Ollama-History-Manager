import os

import argparse
import logging
import subprocess

HISTORY_PATH = os.path.join(os.path.abspath(os.path.dirname(__file__)), "history")

def get_history_file(channel: str) -> (str, bool):
    for name in os.listdir(HISTORY_PATH):
        if name == channel + ".txt":
            return os.path.join(HISTORY_PATH, name), True
    return os.path.join(HISTORY_PATH, channel + ".txt"), False

def generate_response(history: str) -> str:
    command = "curl --request POST --silent --data \'{\"model\": \"nauticock\", \"stream\": false, \"messages\": [" + history + "]}\' http://localhost:11434/api/chat | jq \'.message.content\'"
    try:
        output = subprocess.run(command, capture_output=True)
        if not output.stderr:
            logger.info("Generation command successfully run")
            return output.stdout.decode("utf-8")
        else:
            logger.warning("Generation command failed")
            return None
    except Exception as e:
        logger.warning("subprocess call failed")
        return None

if __name__=="__main__":
    log_file = "bot.log"
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] %(levelname)-8s %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        handlers=[logging.FileHandler(log_file), logging.StreamHandler()],
    )
    logger = logging.getLogger(__name__)

    parser = argparse.ArgumentParser(description="Ollama History Parser")
    parser.add_argument("--user", "-u", help="Username of user")
    parser.add_argument("--prompt", "-p", help="Prompt")
    parser.add_argument("--channel", "-c", help="Channel of prompt")

    args = parser.parse_args()

    filename, exists = get_history_file(args.channel)
    print(filename)
    if exists:
        logger.info(f"Appending to {filename}")
        with open(filename, 'a') as f:
            f.write(",{\"role\": \"user\", \"content\": " + f"\"{args.user} asks: {args.prompt}\"" + "}")
    else:
        logger.info(f"Creating {filename}")
        with open(filename, 'x') as f:
            f.write("{\"role\": \"user\", \"content\": " + f"\"{args.user} asks: {args.prompt}\"" + "}")
    with open(filename) as f:
        history = f.read()

    response = generate_response(history)
    if not response is None:
        with open(filename, 'a') as f:
            f.write(",{\"role\": \"assistant\", \"content\": " + f"\"{response}\"" + "}")
    print(response)