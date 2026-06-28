#!/usr/bin/env python3

import json
import requests

from config import (
    CHAT_ENDPOINT,
    MODELS_ENDPOINT,
    HEALTH_ENDPOINT,
    MODEL_NAME,
    TEMPERATURE,
    MAX_TOKENS,
    SYSTEM_PROMPT,
)


class LlamaClient:

    def __init__(self):

        self.model = MODEL_NAME

        if self.model is None:
            self.model = self.detect_model()

    def health(self):

        try:
            r = requests.get(
                HEALTH_ENDPOINT,
                timeout=5,
            )

            return r.status_code == 200

        except Exception:

            return False

    def detect_model(self):

        r = requests.get(
            MODELS_ENDPOINT,
            timeout=10,
        )

        r.raise_for_status()

        data = r.json()

        if "data" not in data:
            raise RuntimeError("No models returned by llama.cpp")

        return data["data"][0]["id"]

    def chat(self, prompt):

        payload = {

            "model": self.model,

            "messages": [

                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },

                {
                    "role": "user",
                    "content": prompt,
                }

            ],

            "temperature": TEMPERATURE,

            "max_tokens": MAX_TOKENS,

        }

        r = requests.post(
            CHAT_ENDPOINT,
            json=payload,
            timeout=900,
        )

        r.raise_for_status()

        data = r.json()

        return data["choices"][0]["message"]["content"]


if __name__ == "__main__":

    client = LlamaClient()

    print()

    print("Health :", client.health())

    print("Model  :", client.model)

    print()

    reply = client.chat(
        "Reply with exactly: llama.cpp connection successful."
    )

    print(reply)

