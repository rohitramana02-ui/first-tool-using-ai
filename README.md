# Tool-Using AI Agent (Gemini)

A small Python script where an AI model (Google Gemini) calls a function I wrote to look up product prices from a local file (`products.json`).

I built this to understand how "tool use" (function calling) works: the model can't read my files or run my code, so it asks my script to do it and then uses the result in its answer.

## How the tool-use loop works

1. **Ask.** The script sends the user's question to Gemini, e.g. "How much does a mouse cost?"
2. **Describe the tool.** In the same request, the script sends a description of `get_price`: its name, what it does, and what input it needs. Gemini has no other way of knowing the function exists.
3. **Model asks for the tool.** Instead of answering, Gemini replies with a function call: "run `get_price` with `product_name = mouse`". It does not run anything itself.
4. **My code runs the function.** The script reads `products.json`, finds the price, and wraps it as a function response.
5. **Send the result back.** The script sends the whole conversation again, now including the function response. Gemini reads it and writes the final answer in plain language.

The loop in `main.py` repeats steps 2–4 as long as the model keeps asking for functions, and stops when it answers normally.

## Setup

1. Get a free API key at https://aistudio.google.com/apikey (no credit card needed).
2. Run:

```bash
git clone [https://github.com/rohitramana02-ui/first-tool-using-ai](https://github.com/rohitramana02-ui/first-tool-using-ai)
cd first-tool-using-ai
pip install -r requirements.txt

# Windows PowerShell:
$env:GEMINI_API_KEY="your-key-here"
```

## Run

```bash
python main.py
```

Example output (wording will differ):

```text
User: How much does a mouse cost?
[Tool call] get_price({'product_name': 'mouse'})
[Tool result] {'product': 'mouse', 'price_inr': 499}
Assistant: A mouse costs ₹499.
```

If you ask for a product that isn't in `products.json` (like a monitor), the function returns an error plus the list of available products so the model can tell you what is in stock.

## Files

* `main.py` : the script, tool definition, and loop
* `products.json` : the local data the function reads
* `requirements.txt` : Python dependency (`google-genai`)

## What I learned

* The model only decides *when* to call a function and *with what input*. My code does the actual work.
* The function result goes back in the conversation so the model can use it.
* A clear function description matters, because the model picks tools based on it.
