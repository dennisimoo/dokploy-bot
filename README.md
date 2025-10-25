# Dokploy Bot

A Python-based knowledge assistant that uses Claude AI to generate synthetic Q&A pairs from Dokploy documentation and answer questions about Dokploy.

## Overview

This bot processes Dokploy documentation context to create a comprehensive knowledge base through synthetic Q&A pair generation. It can then use this knowledge base to answer questions about Dokploy features, setup, configuration, deployment, and troubleshooting.

## Features

- **Knowledge Base Generation**: Automatically generates diverse Q&A pairs from Dokploy documentation
- **Smart Batching**: Generates up to 270,000 tokens worth of Q&A pairs across multiple API calls
- **Duplicate Prevention**: Tracks previously generated questions to ensure unique coverage
- **Interactive Q&A**: Ask questions about Dokploy using the generated knowledge base
- **Auto-Answer Mode**: Automatically answers questions from `question.txt` if present
- **Token Management**: Monitors input/output tokens to stay within API limits

## Requirements

- Python 3.7+
- Anthropic Claude API key
- Required packages (see `requirements.txt`)

## Installation

1. Clone or download this repository

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the project root:
```
CLAUDE_API_KEY=your_api_key_here
```

4. Add your Dokploy documentation to `context.txt`

## Usage

### Interactive Mode

Run the bot:
```bash
python main.py
```

Choose from the available options:
1. Generate Q&A pairs from context.txt
2. Ask a question about Dokploy
3. Exit

### Auto-Answer Mode

Create a `question.txt` file with your question:
```bash
echo "How do I deploy a Docker application in Dokploy?" > question.txt
```

Run the bot - it will automatically answer and exit:
```bash
python main.py
```

## Project Structure

```
dokploy-bot/
├── main.py              # Main application
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables (API key)
├── context.txt          # Dokploy documentation source
├── prompt.txt           # Generated Q&A knowledge base
└── question.txt         # Optional: Auto-answer question file
```

## How It Works

### Q&A Generation

1. Reads Dokploy context from `context.txt`
2. Uses Claude Sonnet 4.5 to generate diverse Q&A pairs
3. Generates in batches, tracking previously created questions
4. Continues until reaching ~270k tokens or coverage is complete
5. Saves the knowledge base to `prompt.txt`

### Question Answering

1. Loads the generated knowledge base from `prompt.txt`
2. Uses Claude Sonnet 4.5 to answer questions based on the knowledge base
3. Provides detailed, comprehensive answers with code examples and steps

## Configuration

### Token Limits

- Maximum total Q&A generation: 270,000 tokens (configurable in `main.py`)
- Maximum output per batch: 64,000 tokens
- Input token limit: 200,000 tokens per request

### Model

The bot uses `claude-sonnet-4-5-20250929` with a 30-minute timeout for large responses.

## Security Notes

- Never commit your `.env` file with API keys to version control
- Add `.env` to `.gitignore` if using git
- Keep your `CLAUDE_API_KEY` secure and private

## API Costs

This bot makes API calls to Claude. Be aware of:
- Multiple API calls during Q&A generation (can be 3-10+ calls)
- Large token consumption (up to 270k output tokens)
- Monitor your Anthropic API usage and costs

## Troubleshooting

**Error: prompt.txt not found**
- Generate Q&A pairs first (option 1) before asking questions

**Warning: context.txt seems empty or too short**
- Ensure `context.txt` contains substantial Dokploy documentation

**Input would exceed 200k token limit**
- The accumulated Q&A pairs are too large to include in the next prompt
- The bot will stop generation automatically

**Claude indicated it cannot generate more unique Q&A pairs**
- All major topics from the context have been covered
- The generated knowledge base is comprehensive

## License

This project is provided as-is for working with Dokploy documentation.
