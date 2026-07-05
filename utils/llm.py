"""LLM utility functions."""
import os
import json


def ask_llm(prompt: str) -> str:
    """Send prompt to LLM and get response."""
    backend = os.environ.get("LLM_BACKEND", "openai")
    if backend == "bedrock":
        return _bedrock(prompt)
    return _openai(prompt)


def ask_llm_with_image(prompt: str, image_path: str) -> str:
    """Send prompt + image to vision-capable LLM."""
    import base64
    from openai import OpenAI

    client = OpenAI()
    with open(image_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode()

    resp = client.chat.completions.create(
        model="gpt-4o",
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}},
            ],
        }],
        temperature=0.2,
    )
    return resp.choices[0].message.content


def _openai(prompt: str) -> str:
    from openai import OpenAI
    client = OpenAI()
    resp = client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message.content


def _bedrock(prompt: str) -> str:
    import boto3
    client = boto3.client("bedrock-runtime", region_name=os.environ.get("AWS_REGION", "us-west-2"))
    resp = client.invoke_model(
        modelId=os.environ.get("BEDROCK_MODEL", "anthropic.claude-3-sonnet-20240229-v1:0"),
        body=json.dumps({
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": 4096,
            "messages": [{"role": "user", "content": prompt}],
        }),
    )
    return json.loads(resp["body"].read())["content"][0]["text"]
