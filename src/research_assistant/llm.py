from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from research_assistant.config import Settings


class MissingLLMConfigurationError(RuntimeError):
    pass


class OfflineChatModel(BaseChatModel):
    """Small deterministic fallback for local tests and API smoke runs."""

    @property
    def _llm_type(self) -> str:
        return "offline-chat-model"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        last = messages[-1].content if messages else ""
        content = (
            "Offline mode response. Configure OPENAI_API_KEY for production LLM output.\n\n"
            f"Request summary: {str(last)[:700]}"
        )
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content=content))])


def build_chat_model(settings: Settings) -> BaseChatModel:
    if not settings.openai_api_key:
        return OfflineChatModel()
    return ChatOpenAI(model=settings.chat_model, api_key=settings.openai_api_key, temperature=0.2)


def build_embeddings(settings: Settings):
    if not settings.openai_api_key:
        raise MissingLLMConfigurationError("OPENAI_API_KEY is required to create embeddings.")
    return OpenAIEmbeddings(model=settings.embedding_model, api_key=settings.openai_api_key)
