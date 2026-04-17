import os
import re

md_file = "samples/test_sample02.md"
if not os.path.exists(md_file):
    print("Markdown file not found.")
    exit(1)

with open(md_file, "r", encoding="utf-8") as f:
    text = f.read()

def repl(m):
    raw_id = m.group(1)
    safe_id = raw_id.replace('\\_', '_').replace('\\', '')
    safe_name = re.sub(r'[^\w\u3000-\u9fff\uff00-\uffef\-]', '_', safe_id)
    return f"![{safe_id}](../output/test_sample02/{safe_name}.png)"

new_text = re.sub(r'\{\{image:\\\[(.*?)\\\]\}\}', repl, text)

with open(md_file, "w", encoding="utf-8") as f:
    f.write(new_text)

print(f"Embedded images securely in {md_file} using relative paths compatible with Obsidian!")
