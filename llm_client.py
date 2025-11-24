from openai import OpenAI
import os

_client = OpenAI(api_key=os.environ["OPENIAI_API_KEY"])
llm_model = "gpt-3.5-turbo"

def chat(prompt: str, system: str = "You are a helpful finance assistant.", model: str | None = None, temperature: float = 0.2) -> str:
    m = model or llm_model
    resp = _client.chat.completions.create(
        model=m,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
        temperature=temperature,
    )
    return resp.choices[0].message.content