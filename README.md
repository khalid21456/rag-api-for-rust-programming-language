# Ferris: RAG Chatbot for Learning Rust

Ferris answers questions about Rust using *The Rust Programming Language* book. It finds the most relevant passages in the book and asks an LLM to answer from those passages only. This repository contains the backend.

## Demo

![Ferris chat showing a Rust code example, an answer about println! and the saved chats](image.png)

## How it works

![Architecture of the Ferris RAG chatbot](Edit_the_provided_software_architecture_diagram_i-1798382050025.jpg)

### 1. Ingestion (run once)

`src/ingest.py` prepares the book for search:

1. Load the PDF and split it into chunks of up to 512 tokens.
2. Turn each chunk into a vector with OpenAI's embedding model `text-embedding-ada-002`. (You can use your favorite embedding model)
3. Store the 919 chunks and their vectors in ChromaDB.

### 2. Question and answer

1. The user asks a question in the React frontend.
2. The frontend sends it to `POST /ask`.
3. The backend embeds the question and gets the 5 closest chunks from ChromaDB.
4. GPT-4o receives the chunks and the question, and answers from the chunks only. If the answer isn't there, it replies `I DO NOT KNOW`.
5. The question and answer are saved together in MongoDB.
6. The answer is returned to the frontend.

Each question is answered on its own: earlier messages are saved but not sent to the model.

## Components

| Component | Role |
|---|---|
| FastAPI | HTTP API |
| LangChain | PDF loading, splitting, retrieval and model calls |
| ChromaDB | Vector search over the book, stored in `src/chroma_db` |
| OpenAI | Embeddings and answers |
| MongoDB | Chat history, in the `chat` collection of `rust_db` |
| React, Tailwind CSS, TanStack Query, Axios | Chat interface (not in this repository) |

## API

| Method | Route | Description |
|---|---|---|
| `POST` | `/ask` | Answer a question, in a new chat or in an existing one with `chat_id` |
| `GET` | `/chats` | List saved chats |
| `GET` | `/chats/{chat_id}` | Get a chat with its messages |
| `DELETE` | `/chats/{chat_id}` | Delete a chat |
| `GET` | `/health` | Check that the API is running |

## Getting started

You need [uv](https://docs.astral.sh/uv/), a running MongoDB server and an OpenAI API key.

1. Create a `.env` file at the root of the repository:

   ```env
   OPENAI_API_KEY="your-key"
   OPENAI_MODEL="gpt-4o"
   MONGODB_URI="mongodb://localhost:27017"
   ```

2. Install the dependencies, then ingest the book. This calls the OpenAI API and takes a minute or more:

   ```bash
   uv sync
   uv run python src/ingest.py
   ```

3. Start the API:

   ```bash
   uv run fastapi dev src/main.py
   ```

The interactive documentation is at http://127.0.0.1:8000/docs.
