# ProcureSense - Autonomous Procurement Agent (MVP)

Quick start:
1. python -m venv venv
2. source venv/bin/activate   # Windows: venv\Scripts\activate
3. pip install -r requirements.txt
4. streamlit run app.py

An interactive Streamlit app that turns natural-language procurement questions into executable pandas analysis using Google Gemini.
Ask things like:

“Which supplier offers the lowest price for laptops?”
“Show me a bar chart of average price by vendor for items over $500”
“Find products with rating > 4.5 and availability issues”

The LLM generates safe Python code → it’s executed in a sandbox → results + optional Plotly charts are displayed instantly.
Features

Load data from demo JSON, uploaded CSV/JSON, or FakeStoreAPI
Natural language → Python code generation via Gemini
Secure, sandboxed code execution
Automatic Plotly figure rendering
Clean UI with prompt examples

Project Structure
procuresense/
├── app.py                  # Main Streamlit app
├── prompts.py              # LLM prompt template
├── gemini_client.py        # Gemini API wrapper (lazy init)
├── executor.py             # Safe code extraction & execution
├── demo_data.json          # Sample supplier dataset
├── sample_prompts.txt      # Example questions
├── requirements.txt        # Dependencies
└── 
Requirements

Python 3.10+
Google Gemini API key (free tier works)

Security Note
Never commit API keys!
If you accidentally hardcoded a key:

Rotate it immediately at https://aistudio.google.com/app/apikey
Remove it from the repo (git rm --cached ...)
Use environment variables or Streamlit secrets instead.

Setup
1. Clone & create virtual environment
Bashgit clone https://github.com/yourusername/procuresense.git
cd procuresense

# Windows
python -m venv .venv
.venv\Scripts\activate

# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
2. Install dependencies
Bashpip install -r requirements.txt
3. Provide your Gemini API key (choose one)
Option A: Environment variable (recommended)
Bash# Windows (Command Prompt)
set GEMINI_API_KEY=your_actual_key_here

# PowerShell
$env:GEMINI_API_KEY="your_actual_key_here"

# macOS / Linux
export GEMINI_API_KEY=your_actual_key_here
Option B: Streamlit secrets (best for deployment)
Create .streamlit/secrets.toml:
tomlGEMINI_API_KEY = "your_actual_key_here"
Option C: Enter in sidebar (quick local testing only)
The app has a password-masked input field.
Running the App
Bashstreamlit run app.py
Usage

Choose data source (Demo data recommended first)
Preview the loaded supplier DataFrame
Type a natural-language procurement question
Click Get Recommendation
Watch Gemini generate & execute code → see results + charts

Sample Prompts (also in sample_prompts.txt)
textWhich vendor has the cheapest price for any product over $1000?
Show a bar chart of average rating by vendor
List all in-stock items priced between $50 and $200, sorted by rating
Find products where price > 3 × average price in category
Implementation Details

prompts.py → BASE_PROMPT forces the model to return only valid Python in triple-backtick blocks and assign to result and/or fig
executor.py → extracts code block, runs in restricted globals (pd, df, plt, go for Plotly)
gemini_client.py → no global client; configures only when called with explicit API key



























IssueFixMissing key inputs argumentYou're creating genai.Client() at import time → use lazy initNo response / empty outputMake sure you pass the key from sidebar/env to call_gemini()FakeStoreAPI failsSwitch to "Demo data" (common in corporate networks)Plotly chart not showingEnsure generated code assigns Plotly figure to variable fig