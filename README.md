# Quest 1: Your First Tool-Using AI

A minimal Python script showing how Gemini can call a local function (`get_product_price`) to answer a question using data from `products.json`.

## Tool-Use Loop Explained
1. **Prompt + Schema Dispatch:** The script sends the user's question and a `FunctionDeclaration` for `get_product_price` to Gemini.
2. **Tool Call Decision:** Gemini inspects the request and returns a `function_call` instead of guessing a price.
3. **Local Execution:** Python reads `products.json` and runs `get_product_price` with the arguments Gemini chose.
4. **Result Handoff:** The function output is appended to the conversation history and sent back to Gemini.
5. **Final Synthesis:** Gemini combines the verified tool output with the user's question to produce the final answer.

## Run Locally
```bash
pip install -r requirements.txt
export GEMINI_API_KEY="your_api_key_here"
python agent.py
