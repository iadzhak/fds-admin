from langchain_openai import ChatOpenAI

from src.core import settings

yandex_model = ChatOpenAI(
    api_key=settings.yandex_api_key,
    base_url=settings.yandex_base_url,
    model=settings.yandex_model,
    organization=settings.yandex_organization,
    temperature=0.1,
)
