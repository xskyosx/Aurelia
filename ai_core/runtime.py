"""Provider-neutral assistant runtime for AURÉLIA."""
import json
import os
import urllib.error
import urllib.request

SYSTEM_PROMPT = ("You are AURÉLIA, assistant for the UG-013 virtual laboratory. "
    "Distinguish established science, active research, hypotheses, speculative "
    "design, and simulation. Never claim a simulation proves physics. Do not "
    "execute arbitrary code or take external actions. Ask before consequential "
    "actions. Preserve user agency, privacy, and safety.")

class LocalProvider:
    """Offline deterministic baseline; this is not a large language model."""
    name = "local-rule-based"
    def generate(self, messages):
        prompt = messages[-1].get("content", "") if messages else ""
        lowered = prompt.lower()
        if any(word in lowered for word in ("experiment", "k2", "simulation")):
            return ("AURÉLIA local core is online. I can help inspect K2 experiment "
                    "results and assumptions. These outputs are software simulations, "
                    "not physical measurements.")
        if any(word in lowered for word in ("hello", "hi", "hey")):
            return "AURÉLIA local core online. LUNA, ADA, and AURORA roles are ready."
        return ("AURÉLIA is running offline rule-based mode. Set AURELIA_AI_MODEL "
                "and AURELIA_AI_API_KEY to enable a hosted model.")

class OpenAICompatibleProvider:
    """Hosted Chat Completions adapter; credentials remain outside the repo."""
    name = "openai-compatible"
    def __init__(self, api_key=None, model=None, base_url=None, timeout=45):
        self.api_key = api_key or os.environ.get("AURELIA_AI_API_KEY")
        self.model = model or os.environ.get("AURELIA_AI_MODEL")
        self.base_url = (base_url or os.environ.get("AURELIA_AI_BASE_URL",
                         "https://api.openai.com/v1")).rstrip("/")
        self.timeout = timeout
        if not self.api_key:
            raise ValueError("AURELIA_AI_API_KEY is required for hosted mode")
        if not self.model:
            raise ValueError("AURELIA_AI_MODEL is required for hosted mode")
    def generate(self, messages):
        payload = {"model": self.model, "messages": messages, "temperature": 0.3}
        request = urllib.request.Request(self.base_url + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Authorization": "Bearer " + self.api_key,
                     "Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise RuntimeError("Hosted AI request failed (HTTP %s): %s" %
                               (exc.code, detail)) from exc
        except urllib.error.URLError as exc:
            raise RuntimeError("Hosted AI connection failed: %s" % exc) from exc
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Hosted AI returned an unexpected response shape") from exc

class FallbackProvider:
    """Try a primary provider and fall back locally when it fails."""
    name = "hosted-with-offline-fallback"
    def __init__(self, primary, fallback=None):
        self.primary = primary
        self.fallback = fallback or LocalProvider()
        self.last_provider = None
        self.last_error = None
    def generate(self, messages):
        try:
            answer = self.primary.generate(messages)
            self.last_provider, self.last_error = self.primary.name, None
            return answer
        except Exception as exc:
            self.last_provider, self.last_error = self.fallback.name, str(exc)
            return self.fallback.generate(messages)

class AureliaCore:
    """Conversation coordinator with bounded in-memory context."""
    def __init__(self, provider=None, history_limit=12):
        self.provider = provider or LocalProvider()
        self.history_limit = max(2, int(history_limit))
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
    def ask(self, prompt):
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt must be a non-empty string")
        self.history.append({"role": "user", "content": prompt.strip()})
        self.history = [self.history[0]] + self.history[-(self.history_limit - 1):]
        answer = self.provider.generate(self.history)
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("AI provider returned an empty response")
        self.history.append({"role": "assistant", "content": answer.strip()})
        self.history = [self.history[0]] + self.history[-(self.history_limit - 1):]
        return answer.strip()

def build_core(mode=None):
    selected = (mode or os.environ.get("AURELIA_AI_MODE", "local")).lower()
    if selected == "local":
        return AureliaCore(LocalProvider())
    if selected == "hosted":
        return AureliaCore(FallbackProvider(OpenAICompatibleProvider()))
    raise ValueError("AURELIA_AI_MODE must be local or hosted")

def main():
    core = build_core()
    print("AURÉLIA core (%s). Type /quit to exit." % core.provider.name)
    while True:
        try:
            prompt = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAURÉLIA offline."); break
        if prompt.lower() in ("/quit", "/exit"): break
        if prompt:
            try: print("aurelia> " + core.ask(prompt))
            except Exception as exc: print("aurelia> Request error: %s" % exc)

if __name__ == "__main__":
    main()
