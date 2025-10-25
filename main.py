import os
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Claude client
client = Anthropic(api_key=os.getenv('CLAUDE_API_KEY'))

def read_context():
    """Read the Dokploy context from context.txt"""
    with open('context.txt', 'r', encoding='utf-8') as f:
        return f.read()

def estimate_tokens(text):
    """Rough token estimation: ~1 token per 4 characters"""
    return len(text) // 4

def generate_qa_pairs(context, max_total_tokens=270000):
    """Generate synthetic Q&A pairs from the context using Claude"""
    all_qa_pairs = []
    total_tokens = 0
    batch_num = 1

    print(f"Target: Generate Q&A pairs up to ~{max_total_tokens:,} tokens\n")

    while total_tokens < max_total_tokens:
        remaining_tokens = max_total_tokens - total_tokens

        # Build the prompt with previously generated Q&A pairs to avoid duplicates
        previous_qa = "\n\n---\n\n".join(all_qa_pairs) if all_qa_pairs else "None yet."

        prompt = f"""Based on the following information about Dokploy, generate as many NEW and diverse question and answer pairs as possible.
The questions should cover different aspects like features, setup, configuration, troubleshooting, deployment, Docker, databases, monitoring, etc.

Make answers DETAILED and COMPREHENSIVE. Include code examples, commands, and specific steps when relevant.

IMPORTANT: Do NOT repeat any questions that have already been generated. Cover NEW topics and angles.

If you cannot generate any more unique questions from the context (because there's not enough information or everything has been covered), just output the word "STOP" and nothing else.

Format each Q&A pair exactly like this:
Q: [question here]
A: [detailed answer here]

---

Context about Dokploy:
{context}

---

Previously generated Q&A pairs (DO NOT REPEAT THESE):
{previous_qa}

---

Generate NEW Q&A pairs now (make them detailed and comprehensive):"""

        # Check if input would exceed 200k token limit
        input_tokens = estimate_tokens(prompt)
        if input_tokens > 200000:
            print(f"Input would exceed 200k token limit (~{input_tokens:,} tokens). Stopping to stay within limits.")
            break

        print(f"Batch {batch_num}: Generating Q&A pairs... (Input: ~{input_tokens:,} tokens)")

        message = client.messages.create(
            model="claude-sonnet-4-5-20250929",
            max_tokens=64000,  # Maximum output tokens for Sonnet 4.5
            messages=[
                {"role": "user", "content": prompt}
            ],
            timeout=1800.0  # 30 minutes timeout for large responses
        )

        batch_content = message.content[0].text

        # Check if Claude says it can't generate more
        if "STOP" in batch_content.strip().upper()[:50] or len(batch_content.strip()) < 100:
            print(f"Claude indicated it cannot generate more unique Q&A pairs. Stopping.")
            break

        batch_tokens = estimate_tokens(batch_content)

        # Check if adding this batch would exceed limit
        if total_tokens + batch_tokens > max_total_tokens:
            print(f"Stopping: Would exceed {max_total_tokens:,} token limit")
            break

        all_qa_pairs.append(batch_content)
        total_tokens += batch_tokens

        print(f"  Added ~{batch_tokens:,} tokens (Total: ~{total_tokens:,} tokens)")

        # Stop if we're close to the limit
        if remaining_tokens < 10000:
            print(f"Approaching token limit, stopping at ~{total_tokens:,} tokens")
            break

        batch_num += 1

    print(f"\nGenerated ~{total_tokens:,} tokens across {batch_num} batches")
    return "\n\n---\n\n".join(all_qa_pairs)

def save_qa_pairs(qa_pairs):
    """Save the Q&A pairs to prompt.txt"""
    with open('prompt.txt', 'w', encoding='utf-8') as f:
        f.write("=== DOKPLOY KNOWLEDGE BASE ===\n\n")
        f.write(qa_pairs)

    tokens = estimate_tokens(qa_pairs)
    print(f"Q&A pairs saved to prompt.txt (~{tokens:,} tokens)")

def ask_question(question):
    """Ask a question about Dokploy using the generated knowledge base"""
    # Read the existing Q&A pairs
    try:
        with open('prompt.txt', 'r', encoding='utf-8') as f:
            knowledge_base = f.read()
    except FileNotFoundError:
        print("Error: prompt.txt not found. Please generate Q&A pairs first.")
        return

    prompt = f"""You are a Dokploy expert. Use the following knowledge base to answer the question.

{knowledge_base}

---

Question: {question}

Answer:"""

    message = client.messages.create(
        model="claude-sonnet-4-5-20250929",
        max_tokens=64000,  # Maximum output tokens for Sonnet 4.5
        messages=[
            {"role": "user", "content": prompt}
        ],
        timeout=1800.0  # 30 minutes timeout for large responses
    )

    return message.content[0].text

def main():
    # Check if question.txt exists - if yes, auto-answer and exit
    if os.path.exists('question.txt'):
        print("=== Dokploy Bot ===\n")
        print("Found question.txt, answering automatically...\n")

        with open('question.txt', 'r', encoding='utf-8') as f:
            question = f.read().strip()

        if question:
            print(f"Question: {question}\n")
            print("Thinking...")
            answer = ask_question(question)
            print(f"\nAnswer:\n{answer}")
        else:
            print("Error: question.txt is empty")

        return

    print("=== Dokploy Bot ===\n")
    print("1. Generate Q&A pairs from context.txt")
    print("2. Ask a question about Dokploy")
    print("3. Exit")

    choice = input("\nChoose an option (1-3): ").strip()

    if choice == "1":
        print("\nReading context.txt...")
        context = read_context()

        if len(context.strip()) < 50:
            print("Warning: context.txt seems empty or too short. Please add Dokploy information first.")
            return

        print("\nGenerating maximum Q&A pairs (up to ~270k tokens)...")
        print("This will make multiple API calls to Claude...\n")

        qa_pairs = generate_qa_pairs(context, max_total_tokens=270000)

        save_qa_pairs(qa_pairs)
        print("\nSuccessfully generated maximum Q&A pairs!")

    elif choice == "2":
        question = input("\nAsk a question about Dokploy: ").strip()
        if question:
            print("\nThinking...")
            answer = ask_question(question)
            print(f"\nAnswer:\n{answer}")
        else:
            print("No question provided.")

    elif choice == "3":
        print("Goodbye!")
    else:
        print("Invalid choice.")

if __name__ == "__main__":
    main()
