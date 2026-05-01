import sys
import requests
from config import OPENROUTER_API_KEY, MODEL
from colorama import init, Fore, Style
import threading
import time
import random

init(autoreset=False)

API_URL = "https://openrouter.ai/api/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost",
    "X-Title": "Buddy AI Terminal Helper"
}

if len(sys.argv) < 2:
    print("Usage: buddy <your question>")
    sys.exit(0)

user_prompt = " ".join(sys.argv[1:])

system_prompt = (
    "You are a terminal AI assistant. "
    "If the user asks about git, shell, docker, PostgreSQL, Linux commands, or coding tasks, "
    "respond with the proper command. "
    "Otherwise, respond with normal text. "
    "Do not add any prefixes like 'AI:' or 'Command:'. "
    "Always be concise. Output plain text only."
)

payload = {
    "model": MODEL,
    "messages": [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ],
    "temperature": 0.3,
    "max_tokens": 300
}

# Loading animation
loading = True
def show_loading():
    chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    messages = ["Thinking", "Processing", "Working on it", "Analyzing", "Computing"]
    msg = random.choice(messages)
    i = 0
    while loading:
        sys.stdout.write(f'\r{Fore.CYAN}{msg} {chars[i % len(chars)]} ')
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1

thread = threading.Thread(target=show_loading, daemon=True)
thread.start()

try:
    response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
    loading = False
    thread.join(timeout=1)
    sys.stdout.write('\r' + ' ' * 30 + '\r')

    if response.status_code != 200:
        print(Fore.RED + f"Error: API returned status {response.status_code}")
        sys.exit(1)

    ai_message = response.json()["choices"][0]["message"]["content"]

except KeyboardInterrupt:
    loading = False
    sys.stdout.write('\r' + ' ' * 30 + '\r')
    print(Fore.YELLOW + "\nCancelled by user.")
    sys.exit(0)
except requests.exceptions.Timeout:
    loading = False
    sys.stdout.write('\r' + ' ' * 30 + '\r')
    print(Fore.RED + "Error: Request timed out. API is slow/overloaded. Try again.")
    sys.exit(1)
except requests.exceptions.ConnectionError:
    loading = False
    sys.stdout.write('\r' + ' ' * 30 + '\r')
    print(Fore.RED + "Error: Connection failed. Check your internet.")
    sys.exit(1)
except Exception as e:
    loading = False
    sys.stdout.write('\r' + ' ' * 30 + '\r')
    print(Fore.RED + f"Error: {type(e).__name__}")
    sys.exit(1)

# Remove code block markers
for marker in ["```bash", "```python", "```"]:
    ai_message = ai_message.replace(marker, "")
ai_message = ai_message.strip()

# Format output for better readability with typewriter effect
lines = ai_message.split('\n')
for line in lines:
    line = line.strip()
    if not line:
        print()
        continue

    if line.startswith('**') and line.endswith('**'):
        color = Fore.YELLOW
        text = line.replace('**', '')
    elif '**' in line or '*' in line:
        i = 0
        while i < len(line):
            if i < len(line) - 1 and line[i:i+2] == '**':
                end = line.find('**', i + 2)
                if end != -1:
                    bold_text = line[i+2:end]
                    sys.stdout.write(Fore.YELLOW)
                    for char in bold_text:
                        sys.stdout.write(char)
                        sys.stdout.flush()
                        time.sleep(0.01)
                    sys.stdout.write(Fore.LIGHTGREEN_EX)
                    i = end + 2
                else:
                    sys.stdout.write(Fore.LIGHTGREEN_EX + line[i])
                    sys.stdout.flush()
                    time.sleep(0.01)
                    i += 1
            elif line[i] == '*':
                end = line.find('*', i + 1)
                if end != -1:
                    italic_text = line[i+1:end]
                    sys.stdout.write(Fore.YELLOW)
                    for char in italic_text:
                        sys.stdout.write(char)
                        sys.stdout.flush()
                        time.sleep(0.01)
                    sys.stdout.write(Fore.LIGHTGREEN_EX)
                    i = end + 1
                else:
                    sys.stdout.write(Fore.LIGHTGREEN_EX + line[i])
                    sys.stdout.flush()
                    time.sleep(0.01)
                    i += 1
            else:
                sys.stdout.write(Fore.LIGHTGREEN_EX + line[i])
                sys.stdout.flush()
                time.sleep(0.01)
                i += 1
        sys.stdout.write(Style.RESET_ALL)
        print()
        continue
    elif line.startswith('- ') or line.startswith('* '):
        color = Fore.CYAN
        text = '  • ' + line[2:]
    elif any(cmd in line for cmd in ['git ', 'docker ', 'npm ', 'pip ', 'curl ', 'wget ', 'cd ', 'mkdir ', 'speedtest', 'python', 'node', 'java']):
        color = Fore.GREEN
        text = '  ' + line
    else:
        color = Fore.LIGHTGREEN_EX
        text = line

    sys.stdout.write(color)
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush()
        time.sleep(0.01)
    sys.stdout.write(Style.RESET_ALL)
    print()
