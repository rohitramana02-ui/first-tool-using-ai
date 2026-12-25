import json
import os
from pathlib import Path
from google import genai
from google.genai import types

DATA_PATH = Path(__file__).parent / "products.json"
MODEL_NAME = "gemini-3.5-flash-lite"



def get_product_price(product_name: str) -> dict:
    """Look up a product's price from the local products.json file."""
    catalog = json.loads(DATA_PATH.read_text(encoding="utf-8"))
    query = product_name.strip().lower()

    for key, item in catalog.items():
        if query == key or query in item["name"].lower():
            return {
                "found": True,
                "product": item["name"],
                "price_inr": item["price_inr"],
                "currency": "INR",
            }

    return {
        "found": False,
        "product": product_name,
        "available": [v["name"] for v in catalog.values()],
    }

    


def run_tool_loop(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("Set GEMINI_API_KEY in your environment before running.")

    client = genai.Client(api_key=api_key)

    tool_declaration = types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="get_product_price",
                description="Look up a product's price from the local JSON catalog.",
                parameters=types.Schema(
                    type=types.Type.OBJECT,
                    properties={
                        "product_name": types.Schema(
                            type=types.Type.STRING,
                            description="Name of the product, e.g. mouse, keyboard, notebook.",
                        )
                    },
                    required=["product_name"],
                ),
            )
        ]
    )

    config = types.GenerateContentConfig(
        tools=[tool_declaration],
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
        temperature=0.2,
    )

    # Step 1: Send user prompt + tool declaration to the model
    contents = [
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=prompt)],
        )
    ]
    print("[Step 1] Sent prompt and tool schema to Gemini.")

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=config,
    )

    # Step 2: Check if Gemini requested a function call
    function_calls = response.function_calls or []
    if not function_calls:
        print("[Step 2] No tool call requested; returning direct answer.")
        return response.text or ""

    # Preserve the model's turn (including the function_call part) in conversation history
    if response.candidates and response.candidates[0].content:
        contents.append(response.candidates[0].content)

    # Step 3: Execute the local Python function(s)
    response_parts = []
    for call in function_calls:
        args = dict(call.args or {})
        print(f"[Step 3] Executing local tool `{call.name}` with args={args}")

        if call.name == "get_product_price":
            result = get_product_price(str(args.get("product_name", "")))
        else:
            result = {"error": f"Unknown function: {call.name}"}

        response_parts.append(
            types.Part.from_function_response(
                name=call.name,
                response={"result": result},
            )
        )

    # Step 4: Return the tool output(s) to Gemini
    contents.append(types.Content(role="user", parts=response_parts))
    print("[Step 4] Sent tool output back to Gemini for final response.")

    final_response = client.models.generate_content(
        model=MODEL_NAME,
        contents=contents,
        config=config,
    )

    # Step 5: Return grounded final answer
    print("[Step 5] Received final response.")
    return final_response.text or ""


if __name__ == "__main__":
    question = "How much does a wireless mouse cost, and is it under 1000 INR?"
    answer = run_tool_loop(question)
    print("\nFinal Answer:\n" + answer)
