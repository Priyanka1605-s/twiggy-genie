from groq import Groq
from dotenv import dotenv_values

config = dotenv_values(".env")
api_key = config.get("GROQ_API_KEY")

assert api_key, "Groq API key is missing"

client = Groq(api_key=api_key)

print("Groq API key configured")

models = client.models.list()
available = {model.id for model in models.data}

print("\nAvailable models:")
for model in sorted(available):
    print(model)

candidates = [
    "openai/gpt-oss-120b",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
]

for model in candidates:
    if model not in available:
        continue

    try:
        response = client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "user",
                    "content": "Reply with exactly: Twiggy Genie is ready"
                }
            ],
        )

        print("\nWORKING MODEL:", model)
        print("Response:", response.choices[0].message.content)
        print("GROQ GENERATION TEST PASSED")
        break

    except Exception as exc:
        print(model, "failed:", type(exc).__name__)
        print("Status:", getattr(exc, "status_code", None))

else:
    print("No candidate model could generate a response")
