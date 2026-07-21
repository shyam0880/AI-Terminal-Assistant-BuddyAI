# Buddy — AI Terminal Assistant

A lightweight AI-powered terminal assistant that answers your questions directly from the command line. Ask anything — git commands, Linux tips, Docker, coding help, or general questions — and get instant answers with a ChatGPT-like typewriter effect.

---

## Features

- **Two modes**: One-shot (quick questions) and REPL (interactive chat sessions)
- **REPL Mode**: Interactive chat with conversation history and session memory
- **Rich markdown rendering**: Beautiful table formatting powered by Rich library
- **Typewriter effect**: ChatGPT-like animated text output
- **Color-coded output**: Headers, commands, bullets with distinct colors
- **Animated loading spinner**: Visual feedback while waiting for responses
- **Smart table handling**: Automatic sanitization of markdown tables with pipe characters
- **Clean error handling**: Timeout, connection, and API error management
- **Works with OpenRouter**: Free API access or any OpenAI-compatible API

---

## Requirements

- Python 3.7+
- pip packages: `requests`, `colorama`, `rich`
- An API key (see options below)

---

## Getting an API Key

This tool works with **any OpenAI-compatible API**. Here are your options:

| Provider | Free Tier | Speed | Get Key |
|----------|-----------|-------|---------|
| **OpenRouter** | Yes (recommended) | Moderate | [openrouter.ai](https://openrouter.ai) |
| **Groq** | Yes | Very fast | [console.groq.com](https://console.groq.com) |
| **Together AI** | Yes (trial credits) | Fast | [api.together.ai](https://api.together.ai) |
| **OpenAI** | No (paid) | Fast | [platform.openai.com](https://platform.openai.com) |

> OpenRouter is recommended for beginners — it's free and automatically picks the best available model.

---

## Installation

### 1. Clone the repo
```bash
git clone https://github.com/yourusername/buddy-ai.git
cd buddy-ai
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Set up your config
Rename `config.example.py` to `config.py` and fill in your details:
```python
OPENROUTER_API_KEY = "your-api-key-here"
MODEL = "openrouter/auto"
```

**Using a different provider?** Change the `API_URL` in `buddy.py` and set the matching model:

| Provider | API_URL | Example MODEL |
|----------|---------|---------------|
| OpenRouter | `https://openrouter.ai/api/v1/chat/completions` | `openrouter/auto` |
| Groq | `https://api.groq.com/openai/v1/chat/completions` | `llama3-8b-8192` |
| Together AI | `https://api.together.xyz/v1/chat/completions` | `mistralai/Mixtral-8x7B-Instruct-v0.1` |
| OpenAI | `https://api.openai.com/v1/chat/completions` | `gpt-4o-mini` |

### 4. Set up the shortcut (Windows)

Edit `buddy.bat` with the full path to where `buddy.py` is saved:
```bat
@echo off
python C:\your\path\to\buddy.py %*
```

> **Custom name tip:** Rename `buddy.bat` to anything — `ai.bat`, `ask.bat`, `helper.bat`. That name becomes your terminal command. Just keep the path inside pointing to `buddy.py`.

### 5. Add to PATH (run from anywhere)

1. Search **"Environment Variables"** in the Windows Start menu
2. Click **"Edit the system environment variables"**
3. Under **System Variables**, find **Path** → click **Edit**
4. Click **New** and add the folder path where your `.bat` file is saved (e.g. `C:\ai\`)
5. Click **OK** and restart your terminal

Now you can type `buddy` (or whatever you named it) from any terminal window.

---

## Usage

### REPL Mode (Interactive Chat)
Run `buddy` without arguments to start an interactive chat session:
```bash
buddy
```

This launches an interactive REPL where you can have a continuous conversation with the AI. The assistant remembers the conversation history, making follow-up questions natural.

**REPL Features:**
- Conversation memory within the session
- Type `exit` or `quit` to exit
- Press `Ctrl+C` to quit anytime
- Perfect for complex multi-step questions

**Example REPL Session:**
```bash
> buddy
Buddy AI Terminal Assistant
Type 'exit', 'quit', or press Ctrl+C to quit

you: how do I create a git branch
[AI explains git branch creation]

you: what about switching to it?
[AI explains with context from previous question]

you: exit
Goodbye!
```

### One-Shot Mode (Quick Questions)
Pass your question as arguments for a quick one-time answer:
```bash
buddy <your question>
```

**Examples:**
```bash
buddy how to undo last git commit
buddy what is docker compose
buddy explain async await in python
buddy how to check open ports on windows
buddy what is the difference between merge and rebase
```

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| Python | Core language |
| OpenRouter API | AI model access (free) |
| colorama | Terminal colors |
| rich | Markdown rendering and table formatting |
| requests | HTTP API calls |
| threading | Loading animation |

---

## Project Structure

```
buddy-ai/
├── buddy.py              # Main script with REPL and one-shot modes
├── buddy.bat             # Windows shortcut
├── config.example.py     # Config template — rename to config.py and add your key
├── requirements.txt      # Python dependencies
└── README.md
```

---

## What's New

### Version 2.0 Features
- **REPL Mode**: Interactive chat sessions with conversation memory
- **Rich Library Integration**: Beautiful markdown table rendering
- **Table Sanitization**: Automatically fixes malformed markdown tables
- **Enhanced System Prompt**: Better handling of special characters in tables
- **Improved Token Limit**: Increased from 300 to 500 tokens for longer responses
- **Dual Mode Support**: Choose between quick one-shot or interactive REPL

---

## Notes

- `config.py` is in `.gitignore` — never commit your real API key
- The free OpenRouter API can be slow at times — this is expected
- For faster responses, try Groq (free and very fast)
- REPL mode maintains conversation history only during the active session
- Works best on Windows with the `.bat` shortcut setup
- Rich library provides beautiful table formatting in both modes

---

## License

MIT License — free to use, modify, and share.
