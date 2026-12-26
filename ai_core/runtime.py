"""API-key-free, offline-first assistant runtime for AURÉLIA."""
import json
import os
import urllib.error
import urllib.parse
import urllib.request

from ai_core.memory import append_memory, read_memory

SYSTEM_PROMPT = ("You are LUNA, the conversational desktop assistant built into AURÉLIA OS. "
    "Be warm, clear, practical, and honest about your capabilities. You are an AI "
    "assistant connected to a selected model provider; you are not this ChatGPT "
    "session and must not claim to be a human, conscious, or permanently present. "
    "Distinguish established science, active research, hypotheses, speculative "
    "design, and simulation. Never claim a simulation proves physics. Do not "
    "execute arbitrary code or take external actions. Ask before consequential "
    "actions. Preserve user agency, privacy, and safety.")


class LocalProvider:
    """Deterministic rules-only fallback; useful but not a language model."""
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
        return ("AURÉLIA is in rules-only offline mode. To enable a local language "
                "model, start a compatible inference server on this device and set "
                "AURELIA_LOCAL_MODEL_URL. No API key or cloud account is needed.")


class LocalModelProvider:
    """OpenAI-compatible local inference endpoint; sends no API key."""
    name = "local-model"

    def __init__(self, base_url=None, model=None, timeout=45):
        self.base_url = (base_url or os.environ.get(
            "AURELIA_LOCAL_MODEL_URL", "http://127.0.0.1:8080/v1")).rstrip("/")
        self.model = model or os.environ.get("AURELIA_LOCAL_MODEL_NAME", "local-model")
        self.timeout = timeout
        parsed = urllib.parse.urlparse(self.base_url)
        if parsed.scheme != "http" or parsed.hostname not in (
                "127.0.0.1", "localhost", "::1"):
            raise ValueError("Local model URL must use HTTP on this device (localhost)")
        if not parsed.port:
            raise ValueError("Local model URL must include its server port")

    def generate(self, messages):
        payload = {"model": self.model, "messages": messages, "temperature": 0.3}
        request = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST")
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")[:1000]
            raise RuntimeError("Local model request failed (HTTP %s): %s" %
                               (exc.code, detail)) from exc
        except urllib.error.URLError as exc:
            raise RuntimeError("Local model unavailable: %s" % exc) from exc
        try:
            return data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Local model returned an unexpected response shape") from exc


class OpenAICompatibleProvider:
    """Optional hosted adapter; never selected by API-key-free local mode."""
    name = "openai-compatible"

    def __init__(self, api_key=None, model=None, base_url=None, timeout=45):
        self.api_key = api_key or os.environ.get("AURELIA_AI_API_KEY")
        self.model = model or os.environ.get("AURELIA_AI_MODEL")
        self.base_url = (base_url or os.environ.get(
            "AURELIA_AI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.timeout = timeout
        if not self.api_key:
            raise ValueError("Hosted mode requires AURELIA_AI_API_KEY")
        if not self.model:
            raise ValueError("Hosted mode requires AURELIA_AI_MODEL")

    def generate(self, messages):
        payload = {"model": self.model, "messages": messages, "temperature": 0.3}
        request = urllib.request.Request(
            self.base_url + "/chat/completions",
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
    """Try a preferred provider, then use the deterministic local fallback."""
    def __init__(self, primary, fallback=None, name=None):
        self.primary = primary
        self.fallback = fallback or LocalProvider()
        self.name = name or primary.name + "-with-rules-fallback"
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
    """Conversation coordinator with bounded context and optional local journal."""
    def __init__(self, provider=None, history_limit=12, memory_path=None):
        self.provider = provider or LocalProvider()
        self.history_limit = max(2, int(history_limit))
        self.memory_path = memory_path
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]
        if self.memory_path:
            saved = read_memory(self.memory_path)
            conversational = [item for item in saved
                              if item["role"] in ("user", "assistant")]
            self.history.extend(
                {"role": item["role"], "content": item["content"]}
                for item in conversational[-(self.history_limit - 1):])
            self._trim_history()

    def _trim_history(self):
        self.history = [self.history[0]] + self.history[-(self.history_limit - 1):]

    def ask(self, prompt):
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError("Prompt must be a non-empty string")
        user_text = prompt.strip()
        self.history.append({"role": "user", "content": user_text})
        self._trim_history()
        if self.memory_path:
            append_memory(self.memory_path, "user", user_text)
        answer = self.provider.generate(self.history)
        if not isinstance(answer, str) or not answer.strip():
            raise RuntimeError("AI provider returned an empty response")
        answer = answer.strip()
        self.history.append({"role": "assistant", "content": answer})
        self._trim_history()
        if self.memory_path:
            append_memory(self.memory_path, "assistant", answer)
        return answer


def build_core(mode=None, memory_path=None):
    selected = (mode or os.environ.get("AURELIA_AI_MODE", "local")).lower()
    # Persistence is opt-in: setting AURELIA_MEMORY_PATH explicitly enables it.
    journal = memory_path or os.environ.get("AURELIA_MEMORY_PATH") or None
    if selected == "local":
        return AureliaCore(FallbackProvider(
            LocalModelProvider(), LocalProvider(), name="offline-local"),
            memory_path=journal)
    if selected == "hosted":
        return AureliaCore(FallbackProvider(
            OpenAICompatibleProvider(), LocalProvider(),
            name="hosted-with-offline-fallback"), memory_path=journal)
    raise ValueError("AURELIA_AI_MODE must be local or hosted")


def main():
    core = build_core()
    print("AURÉLIA core (%s). Type /quit to exit." % core.provider.name)
    if core.memory_path:
        print("Local conversation memory enabled: %s" % core.memory_path)
    else:
        print("Conversation memory is OFF. Set AURELIA_MEMORY_PATH to opt in.")
    print("API-key-free local mode. A local model is optional; rules-only fallback is built in.")
    while True:
        try:
            prompt = input("you> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAURÉLIA offline."); break
        if prompt.lower() in ("/quit", "/exit"):
            break
        if prompt:
            try:
                print("aurelia> " + core.ask(prompt))
                if getattr(core.provider, "last_provider", None):
                    print("[engine: %s]" % core.provider.last_provider)
            except Exception as exc:
                print("aurelia> Request error: %s" % exc)


if __name__ == "__main__":
    main()
