"""
Integration test: Embedding service via nginx mock
"""

import requests
import os


EMBEDDING_BASE_URL = os.getenv(
    "EMBEDDING_BASE_URL",
    "http://mock-embedding"
)


def test_generate_embedding_contract():
    """
    Проверяет контракт генерации embedding.

    Мы тестируем:
    - HTTP интеграцию
    - Формат ответа
    - Наличие вектора
    """

    payload = {
        "text": "Hello world",
        "model": "test-model"
    }

    response = requests.post(
        f"{EMBEDDING_BASE_URL}/embeddings/generate",
        json=payload,
        timeout=5
    )

    assert response.status_code == 200

    data = response.json()

    # Контракт embedding
    assert "vector_id" in data
    assert "embedding" in data
    assert "dimension" in data

    # Проверяем mock-вектор
    assert isinstance(data["embedding"], list)
    assert len(data["embedding"]) == data["dimension"]

    # Проверяем что это именно mock
    assert data["model_name"] == "test-model"
