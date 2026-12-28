"""A small client for any LLM API that follows the OpenAI chat format."""

import json

import httpx


class LLMError(Exception):
    """The LLM could not be reached, or its answer could not be used."""


def parse_json(text):
    """Read a JSON object from the model's text, with or without a ``` fence."""
    text = (text or "").strip()
    if text.startswith("```"):
        text = text.strip("`").removeprefix("json").strip()
    try:
        data = json.loads(text)
    except json.JSONDecodeError as error:
        raise LLMError("The model did not return valid JSON.") from error
    if not isinstance(data, dict):
        raise LLMError("The model did not return a JSON object.")
    return data


class LLM:
    def __init__(self, api_key, base_url, model, transport=None):
        self.model = model
        self.http = httpx.Client(
            base_url=base_url.rstrip("/") + "/",
            headers={"Authorization": f"Bearer {api_key}"},
            timeout=60,
            transport=transport,  # tests use this to avoid the real internet
        )

    def chat(self, messages, tools=None):
        """Send the conversation and return the model's next message."""
        body = {"model": self.model, "messages": messages}
        if tools:
            body["tools"] = tools
        try:
            response = self.http.post("chat/completions", json=body)
            response.raise_for_status()
            return response.json()["choices"][0]["message"]
        except httpx.HTTPStatusError as error:
            code = error.response.status_code
            reasons = {401: "the API key is wrong", 403: "the API key is not allowed",
                       404: "the model name or address is wrong", 429: "the usage limit is reached"}
            raise LLMError(f"LLM error {code}: {reasons.get(code, 'please try again')}.") from error
        except httpx.HTTPError as error:
            raise LLMError("Could not reach the LLM. Check your internet connection.") from error
        except (KeyError, IndexError, TypeError, ValueError) as error:
            raise LLMError("The LLM sent a reply in an unexpected format.") from error

    def ask_json(self, instructions, text):
        """One question that must be answered with a JSON object."""
        message = self.chat([
            {"role": "system", "content": instructions},
            {"role": "user", "content": text},
        ])
        return parse_json(message.get("content"))
