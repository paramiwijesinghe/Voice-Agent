from openai import OpenAI
from core.config import config


class LLMService:
    def __init__(self):
        self.client = OpenAI(api_key=config.OPENAI_API_KEY)
        self.messages = [
            {"role": "system", "content": config.SYSTEM_PROMPT}
        ]

    def generate_response(self, user_text: str) -> str:
        self.messages.append(
            {"role": "user", "content": user_text}
        )

        try:
            params = {}
            if config.REASONING_EFFORT:
                params["reasoning_effort"] = config.REASONING_EFFORT

            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL,
                messages=self.messages,
                max_completion_tokens=config.MAX_COMPLETION_TOKENS,
                **params,
            )

            choice = response.choices[0]
            answer = choice.message.content

            if not answer or not answer.strip():
                raise RuntimeError(
                    "The LLM returned an empty response. "
                    f"Finish reason: {choice.finish_reason}"
                )

            self.messages.append(
                {"role": "assistant", "content": answer}
            )

            self._trim_history()

            return answer.strip()

        except Exception:
            # Do not retain a user message that received no answer.
            self.messages.pop()
            raise

    def _trim_history(self):
        # Keep the system prompt and the latest conversation messages.
        if len(self.messages) > config.MAX_HISTORY_MESSAGES + 1:
            self.messages = (
                [self.messages[0]]
                + self.messages[-config.MAX_HISTORY_MESSAGES:]
            )

