
import threading
import torch

from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    TextIteratorStreamer
)


MODEL_NAME = "sshleifer/distilbart-cnn-12-6"


def load_model():

    print("Loading Hugging Face model...")

    device = torch.device(
        "cuda" if torch.cuda.is_available() else "cpu"
    )

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)

    model.to(device)
    model.eval()

    print(f"Model loaded successfully on {device}")

    return tokenizer, model


def generate_summary_stream(
    text,
    tokenizer,
    model,
    min_length=40,
    max_length=150
):

    device = next(model.parameters()).device

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        max_length=1024
    )

    inputs = {
        key: value.to(device)
        for key, value in inputs.items()
    }

    streamer = TextIteratorStreamer(
        tokenizer,
        skip_prompt=True,
        skip_special_tokens=True,
        timeout=120.0
    )

    generation_kwargs = {
        **inputs,
        "streamer": streamer,
        "min_length": min_length,
        "max_length": max_length,
        "do_sample": False,
        "num_beams": 1
    }

    errors = []

    def generate():

        try:
            with torch.inference_mode():
                model.generate(**generation_kwargs)

        except Exception as e:
            errors.append(e)
            streamer.end()

    thread = threading.Thread(target=generate)

    thread.start()

    try:

        for chunk in streamer:

            if chunk:
                yield chunk

        if errors:
            raise errors[0]

    finally:
        thread.join(timeout=10)
