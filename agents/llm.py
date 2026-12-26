"""Talk to any AI service that offers the OpenAI chat format, and keep a record of every exchange."""
import json
import os
import time
import urllib.error
import urllib.request

PROVIDERS = {  # name: (address, environment variable holding the key)
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai", "GEMINI_API_KEY"),
    "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY"),
    "openai": ("https://api.openai.com/v1", "OPENAI_API_KEY"),
    "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY"),
}


def parse_json(text):
    """The JSON object in a reply, whether or not the model wrapped it in a code fence or prose."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("no JSON object in the reply")
    return json.loads(text[start:end + 1])


class Chat:
    """One model at one provider, written as "provider:model", for example "gemini:gemini-3.5-flash"."""

    def __init__(self, name, log=None, tries=5, wait=20):
        provider, _, self.model = name.partition(":")
        if provider not in PROVIDERS or not self.model:
            raise ValueError(f'write a model as "provider:model", with a provider from {list(PROVIDERS)}')
        self.name, self.log, self.tries, self.wait = name, log, tries, wait
        self.url, self.key_name = PROVIDERS[provider]

    def _send(self, system, user):
        body = {"model": self.model, "response_format": {"type": "json_object"},
                "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
        request = urllib.request.Request(
            self.url + "/chat/completions", json.dumps(body).encode(),
            {"Authorization": "Bearer " + os.environ[self.key_name], "Content-Type": "application/json",
             "User-Agent": "tennis-market-lab"})  # some providers refuse the default Python agent
        with urllib.request.urlopen(request, timeout=180) as response:
            return json.load(response)["choices"][0]["message"]["content"]

    def ask(self, role, system, user):
        """Send one request and return the reply as a dictionary.  Busy servers and broken JSON are retried."""
        for attempt in range(self.tries):
            try:
                text = self._send(system, user)
                reply = parse_json(text)
                break
            except urllib.error.HTTPError as error:
                if error.code not in (429, 500, 502, 503, 504) or attempt == self.tries - 1:
                    raise
            except (urllib.error.URLError, TimeoutError, ValueError, KeyError, TypeError):
                if attempt == self.tries - 1:
                    raise
            time.sleep(self.wait * (attempt + 1))
        if self.log is not None:
            self.log.append({"role": role, "model": self.name, "system": system, "user": user, "reply": reply})
        return reply


class Scripted:
    """Stands in for a model in tests: gives back prepared replies in order and records what it was asked."""

    def __init__(self, replies, name="scripted"):
        self.replies, self.name, self.asked = list(replies), name, []

    def ask(self, role, system, user):
        self.asked.append({"role": role, "system": system, "user": user})
        return self.replies.pop(0)
