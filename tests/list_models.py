
from app.gemini_client import create_gemini_client


def list_models():
    client = create_gemini_client()

    for model in client.models.list():
        print(model.name)


if __name__ == "__main__":
    list_models()
