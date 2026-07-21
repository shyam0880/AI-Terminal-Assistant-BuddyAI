import sys
import requests
from config import OPENROUTER_API_KEY, MODEL
from colorama import init, Fore, Style
from rich.console import Console
from rich.markdown import Markdown
import threading
import time
import random

init(autoreset=False)
console = Console()

API_URL = "https://openrouter.ai/api/v1/chat/completions"

headers = {
    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost",
    "X-Title": "Buddy AI Terminal Helper"
}

system_prompt = {
    "role": "system",
    "content": (
        "You are a helpful terminal AI assistant. "
        "Answer the user's question directly and concisely. "
        "If they ask about commands (git, shell, docker, PostgreSQL, Linux, coding), provide the command. "
        "If they ask general questions, answer them normally. "
        "Do not add prefixes like 'AI:' or 'Command:'. "
        "Be concise and helpful. "
        "When generating markdown tables, never place a raw '|' character inside a table cell's content. "
        "If a command or value naturally contains '|' (e.g. Docker's PATH|URL syntax), rewrite it using the word 'or' instead, or escape it as '\\|'. "
        "Table rows must have exactly the same number of '|' separators as the header row."
    )
}

def show_loading():
    """Animated loading spinner"""
    chars = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    messages = ["Thinking", "Processing", "Working on it", "Analyzing", "Computing"]
    msg = random.choice(messages)
    i = 0
    while loading:
        sys.stdout.write(f'\r{Fore.CYAN}{msg} {chars[i % len(chars)]}{Style.RESET_ALL} ')
        sys.stdout.flush()
        time.sleep(0.1)
        i += 1

def sanitize_table_block(table_lines):
    """Fix rows with extra pipes by merging overflow into the last column"""
    if not table_lines:
        return table_lines
    
    expected_cols = table_lines[0].count('|')
    sanitized = []
    
    for line in table_lines:
        pipe_count = line.count('|')
        if pipe_count > expected_cols:
            parts = line.split('|')
            # Keep first (expected_cols - 1) parts, merge the rest into the last column
            head = parts[:expected_cols - 1]
            tail = ' '.join(p.strip() for p in parts[expected_cols - 1:] if p.strip())
            line = '|'.join(head) + '|' + tail + '|'
        sanitized.append(line)
    
    return sanitized

def format_and_print(ai_message):
    """Format output with colors and typewriter effect"""
    # Remove code block markers
    for marker in ["```bash", "```python", "```"]:
        ai_message = ai_message.replace(marker, "")
    ai_message = ai_message.replace("`", "")
    ai_message = ai_message.strip()

    # Process lines, grouping consecutive table lines together
    lines = ai_message.split('\n')
    i = 0
    
    while i < len(lines):
        line = lines[i].strip()
        
        # Check if this line starts a table block
        if line.startswith('|'):
            # Collect all consecutive table lines
            table_block = []
            while i < len(lines) and lines[i].strip().startswith('|'):
                table_block.append(lines[i].strip())
                i += 1
            
            # Sanitize and render the entire table block with rich
            table_block = sanitize_table_block(table_block)
            table_text = '\n'.join(table_block)
            console.print(Markdown(table_text))
            continue
        
        # Not a table line - use existing formatting logic
        if not line:
            print()
            i += 1
            continue

        # Determine color and format (existing logic unchanged)
        if line.startswith('**') and line.endswith('**'):
            color = Fore.YELLOW
            text = line.replace('**', '')
        elif '**' in line or '*' in line:
            # Lines with bold/italic text - with typewriter effect
            j = 0
            while j < len(line):
                if j < len(line) - 1 and line[j:j+2] == '**':
                    end = line.find('**', j + 2)
                    if end != -1:
                        bold_text = line[j+2:end]
                        sys.stdout.write(Fore.YELLOW)
                        for char in bold_text:
                            sys.stdout.write(char)
                            sys.stdout.flush()
                            time.sleep(0.01)
                        sys.stdout.write(Fore.LIGHTGREEN_EX)
                        j = end + 2
                    else:
                        sys.stdout.write(Fore.LIGHTGREEN_EX + line[j])
                        sys.stdout.flush()
                        time.sleep(0.01)
                        j += 1
                elif line[j] == '*':
                    end = line.find('*', j + 1)
                    if end != -1:
                        italic_text = line[j+1:end]
                        sys.stdout.write(Fore.YELLOW)
                        for char in italic_text:
                            sys.stdout.write(char)
                            sys.stdout.flush()
                            time.sleep(0.01)
                        sys.stdout.write(Fore.LIGHTGREEN_EX)
                        j = end + 1
                    else:
                        sys.stdout.write(Fore.LIGHTGREEN_EX + line[j])
                        sys.stdout.flush()
                        time.sleep(0.01)
                        j += 1
                else:
                    sys.stdout.write(Fore.LIGHTGREEN_EX + line[j])
                    sys.stdout.flush()
                    time.sleep(0.01)
                    j += 1
            sys.stdout.write(Style.RESET_ALL)
            print()
            i += 1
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

        # Apply color first, then typewriter effect on the text only
        sys.stdout.write(color)
        for char in text:
            sys.stdout.write(char)
            sys.stdout.flush()
            time.sleep(0.01)
        sys.stdout.write(Style.RESET_ALL)
        print()
        i += 1

def call_api(history):
    """Call OpenRouter API with conversation history"""
    global loading
    
    payload = {
        "model": MODEL,
        "messages": history,
        "temperature": 0.3,
        "max_tokens": 500
    }
    
    loading = True
    thread = threading.Thread(target=show_loading, daemon=True)
    thread.start()
    
    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=30)
        loading = False
        thread.join(timeout=1)
        sys.stdout.write('\r' + ' ' * 30 + '\r')
        
        if response.status_code != 200:
            print(Fore.RED + f"Error: API returned status {response.status_code}")
            return None
        
        ai_message = response.json()["choices"][0]["message"]["content"]
        return ai_message
        
    except KeyboardInterrupt:
        loading = False
        sys.stdout.write('\r' + ' ' * 30 + '\r')
        print(Fore.YELLOW + "\nCancelled by user.")
        return None
    except requests.exceptions.Timeout:
        loading = False
        sys.stdout.write('\r' + ' ' * 30 + '\r')
        print(Fore.RED + "Error: Request timed out. API is slow/overloaded. Try again.")
        return None
    except requests.exceptions.ConnectionError:
        loading = False
        sys.stdout.write('\r' + ' ' * 30 + '\r')
        print(Fore.RED + "Error: Connection failed. Check your internet.")
        return None
    except Exception as e:
        loading = False
        sys.stdout.write('\r' + ' ' * 30 + '\r')
        print(Fore.RED + f"Error: {type(e).__name__}")
        return None

def repl_mode():
    """Interactive REPL mode with session memory"""
    print(Fore.GREEN + "Buddy AI Terminal Assistant" + Style.RESET_ALL)
    print(Fore.CYAN + "Type 'exit', 'quit', or press Ctrl+C to quit\n" + Style.RESET_ALL)
    
    history = [system_prompt]
    
    while True:
        try:
            user_input = input("you: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() in ['exit', 'quit']:
                print(Fore.YELLOW + "Goodbye!" + Style.RESET_ALL)
                break
            
            # Add user message to history
            history.append({"role": "user", "content": user_input})
            
            # Call API with full history
            ai_message = call_api(history)
            
            if ai_message:
                # Add assistant response to history
                history.append({"role": "assistant", "content": ai_message})
                
                # Print formatted response with typewriter effect
                format_and_print(ai_message)
                print()  # Blank line for readability
            else:
                # Remove user message if API call failed
                history.pop()
            
        except KeyboardInterrupt:
            print(Fore.YELLOW + "\nGoodbye!" + Style.RESET_ALL)
            break
        except EOFError:
            print(Fore.YELLOW + "\nGoodbye!" + Style.RESET_ALL)
            break

def oneshot_mode(question):
    """One-shot mode for quick questions"""
    history = [
        system_prompt,
        {"role": "user", "content": question}
    ]
    
    ai_message = call_api(history)
    
    if ai_message:
        format_and_print(ai_message)

if __name__ == "__main__":
    loading = False
    
    if len(sys.argv) < 2:
        # No arguments → launch REPL
        repl_mode()
    else:
        # Arguments provided → one-shot mode
        question = " ".join(sys.argv[1:])
        oneshot_mode(question)
