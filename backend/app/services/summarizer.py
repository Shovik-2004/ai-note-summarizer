import re
from dataclasses import dataclass

from app.config import Settings, get_settings


SUMMARY_PROMPT = """Summarize this note for a busy student or professional.
Return 3 to 5 concise bullet points and preserve the most important facts.

Note:
{content}
"""


@dataclass
class SummaryResult:
    summary: str
    provider: str


class Summarizer:
    def __init__(self, settings: Settings | None = None):
        self.settings = settings or get_settings()

    async def summarize(self, content: str) -> SummaryResult:
        if self._can_use_langchain:
            try:
                return SummaryResult(summary=await self._summarize_with_langchain(content), provider="langchain")
            except Exception:
                return SummaryResult(summary=self._fallback_summary(content), provider="local-fallback")

        return SummaryResult(summary=self._fallback_summary(content), provider="local-fallback")

    @property
    def _can_use_langchain(self) -> bool:
        return all(
            [
                self.settings.llm_provider == "openai-compatible",
                self.settings.llm_base_url,
                self.settings.llm_api_key,
                self.settings.llm_model,
            ]
        )

    async def _summarize_with_langchain(self, content: str) -> str:
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_openai import ChatOpenAI

        prompt = ChatPromptTemplate.from_template(SUMMARY_PROMPT)
        model = ChatOpenAI(
            api_key=self.settings.llm_api_key,
            base_url=self.settings.llm_base_url,
            model=self.settings.llm_model,
            temperature=0.2,
        )
        chain = prompt | model
        response = await chain.ainvoke({"content": content[:12000]})
        return str(response.content).strip()

    def _fallback_summary(self, content: str) -> str:
        clean = re.sub(r"\s+", " ", content).strip()
        sentences = re.split(r"(?<=[.!?])\s+", clean)
        meaningful = [sentence.strip() for sentence in sentences if len(sentence.strip()) > 35]

        if not meaningful:
            words = clean.split()
            excerpt = " ".join(words[:80])
            return f"- {excerpt}" if excerpt else "- No summary available."

        scored = sorted(meaningful, key=lambda sentence: (len(self._keywords(sentence)), len(sentence)), reverse=True)
        chosen = scored[:4]
        ordered = [sentence for sentence in meaningful if sentence in chosen]
        return "\n".join(f"- {sentence}" for sentence in ordered)

    def _keywords(self, sentence: str) -> set[str]:
        stop_words = {
            "about",
            "after",
            "again",
            "because",
            "before",
            "between",
            "could",
            "from",
            "have",
            "important",
            "into",
            "more",
            "should",
            "their",
            "there",
            "these",
            "this",
            "through",
            "were",
            "with",
            "would",
        }
        words = re.findall(r"[a-zA-Z][a-zA-Z-]{3,}", sentence.lower())
        return {word for word in words if word not in stop_words}

