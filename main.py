import os
import time

from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables from .env in the project root.
load_dotenv()

# Read the OpenRouter API key from the environment.
api_key = os.getenv("OPENROUTER_API_KEY")
if not api_key:
    raise ValueError("Missing OPENROUTER_API_KEY in .env")

# Create an OpenAI client configured to use the OpenRouter endpoint.
client = OpenAI(api_key=api_key, base_url="https://openrouter.ai/api/v1")

# Pricing in USD per 1M tokens for each model.
PRICES = {
    "openai/gpt-5.5": {"input": 0.03, "output": 0.06},
    "anthropic/claude-opus-4.8": {"input": 0.03, "output": 0.06},
    "openrouter/free": {"input": 0.0, "output": 0.0},
    "poolside/laguna-m.1:free": {"input": 0.0, "output": 0.0},
}

# List of models to query from the spec.
MODELS = [
    "openai/gpt-5.5",
    "anthropic/claude-opus-4.8",
    "openrouter/free",
    "poolside/laguna-m.1:free",
]

# Hardcoded question.
question = "What are the main benefits of using an API gateway in a microservices architecture?"


def ask(question, model):
    """Send a question to a model and return the answer, latency, usage, and cost."""
    start_time = time.perf_counter()

    try:
        response = client.responses.create(
            model=model,
            input=question,
            max_output_tokens=200,
            timeout=60,
        )
    except Exception as exc:
        return {
            "answer": None,
            "latency": None,
            "input_tokens": None,
            "output_tokens": None,
            "cost": None,
            "error": str(exc),
        }

    latency = time.perf_counter() - start_time
    usage = getattr(response, "usage", None)
    input_tokens = getattr(usage, "input_tokens", None) if usage else None
    output_tokens = getattr(usage, "output_tokens", None) if usage else None

    answer_text = None
    fallback_text = getattr(response, "output_text", None)
    if fallback_text:
        answer_text = fallback_text.strip()

    if not answer_text and response.output:
        for message in response.output:
            if getattr(message, "content", None):
                for item in message.content:
                    if getattr(item, "text", None):
                        answer_text = item.text
                        break
                if answer_text:
                    break

    if not answer_text:
        error_message = "No answer returned from model"
        prices = PRICES.get(model, {"input": 0.0, "output": 0.0})
        cost = 0.0
        if input_tokens is not None:
            cost += (input_tokens / 1_000_000) * prices["input"]
        if output_tokens is not None:
            cost += (output_tokens / 1_000_000) * prices["output"]
        return {
            "answer": "No answer returned.",
            "latency": latency,
            "input_tokens": input_tokens,
            "output_tokens": output_tokens,
            "cost": cost,
            "error": error_message,
        }

    prices = PRICES.get(model, {"input": 0.0, "output": 0.0})
    cost = 0.0
    if input_tokens is not None:
        cost += (input_tokens / 1_000_000) * prices["input"]
    if output_tokens is not None:
        cost += (output_tokens / 1_000_000) * prices["output"]

    return {
        "answer": answer_text,
        "latency": latency,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "cost": cost,
        "error": None,
    }


if __name__ == "__main__":
    # Collect results for all models.
    results = []
    for model_id in MODELS:
        result = ask(question, model_id)
        results.append((model_id, result))

    # Print a clean side-by-side comparison table.
    header = f"{'Model':<32}{'Preview':<60}{'Latency':<12}{'Cost':<12}"
    separator = '-' * len(header)
    print(header)
    print(separator)
    for model_id, result in results:
        if result["error"]:
            preview = f"ERROR: {result['error']}"
            latency = '-'
            cost = '-'
        else:
            preview = result["answer"].replace('\n', ' ').strip()
            if len(preview) > 57:
                preview = preview[:57].rstrip() + '...'
            latency = f"{result['latency']:.3f}s" if result['latency'] is not None else '-'
            cost = f"${result['cost']:.6f}" if result['cost'] is not None else '-'

        print(f"{model_id:<32}{preview:<60}{latency:<12}{cost:<12}")
