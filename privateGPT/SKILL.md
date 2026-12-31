---
name: privateGPT
description: Look up the official PrivateGPT documentation (docs.privategpt.dev) live, as Markdown, including the REST API reference, and answer from it with page links. Use this whenever the user asks anything about PrivateGPT (also written privateGPT, private-gpt, PGPT, Zylon's PrivateGPT) or wants to build an application on it — installing or running the server (`private-gpt serve`, Homebrew, uv, Docker), settings files and profiles, connecting a model server (Ollama, LM Studio, llama.cpp, vLLM, cloud gateways), the Messages / embeddings / ingestion / search / files / skills endpoints, document ingestion and retrieval (RAG) with citations, built-in tools (web, database, code execution, MCP), calling it from the Anthropic SDK or LangChain, pointing Claude Code or Claude Desktop at it, the Workbench UI, observability, or a PrivateGPT error — even if the user does not mention the docs. PrivateGPT was rebuilt around a Claude-compatible API, so answers from memory describe the old product and are usually wrong; check the docs first.
---

# PrivateGPT docs

PrivateGPT is an open-source server that sits on top of any OpenAI-compatible model server
(Ollama, LM Studio, llama.cpp, vLLM, ...) and exposes a **Claude (Anthropic) API-compatible**
backend: messages, ingestion and retrieval with citations, tools, skills, files, embeddings.

**Why read the docs instead of answering from memory.** What most models remember is the earlier
PrivateGPT: an OpenAI-style API (`/v1/chat/completions`, `/v1/ingest`), the `pgpt_python` SDK,
Poetry installs with extras, `PGPT_PROFILES`, port 8001. The current product differs on nearly
every one of those points (Anthropic-style `/v1/messages`, the Anthropic SDK as the client,
`private-gpt serve`, port 8080, ingestion under `/v1/artifacts/...`). An answer that mixes the two
gives the user commands and endpoints that do not exist. So read the page before giving any
command, endpoint, setting key, environment variable or default, and treat the pointers in this
file as directions to a page, not as the answer.

## How the docs are exposed

- `https://docs.privategpt.dev/llms.txt`: every page with a one-line summary (about 45 guide
  pages and 50 API reference pages; the whole site is small).
- Any page as Markdown: its URL + `.md` (e.g. `/api-guide/ingestion.md`).
- `https://docs.privategpt.dev/openapi.json` (or `.yaml`): the full OpenAPI 3.1 specification.

## The script

`scripts/pgptdocs.py` (Python 3, standard library only) fetches, searches and cleans pages, with a
one-day cache in `~/.cache/privategpt-docs`. Run it as `python3 <skill-dir>/scripts/pgptdocs.py`.

| Command | Use |
|---|---|
| `index [WORD...]` | List pages whose title, path or summary contains every word. No words: the whole site map. |
| `search WORD...` | Full-text search over every page; prints each matching page with the matching lines and the heading they sit under. The first run downloads all pages (a few seconds). |
| `page PATH_OR_URL [--grep RE] [--max N]` | One page as clean Markdown. `--grep` keeps only the sections that match. |

`index` and `search` take `--guides` or `--api` to limit them to the guides or to the API
reference. Every word must match (case-insensitive), so use one or two distinctive words
(`search OPENAI_EMBEDDING_API_BASE`, `search citations`), not a sentence. If nothing matches,
drop a word or try a synonym.

Because the site is small, reading two or three whole pages is cheap. Prefer that to guessing
from a search snippet.

## Workflow

1. **Find the page.** Use the map below, or `index` / `search`.
2. **Read it** with `page`. For application code, read the guide page (worked examples with curl
   and SDK calls) and then the matching API reference page (exact request and response fields).
3. **Answer with the source.** Give the page URL for each fact that the user will act on.
   Where the docs do not cover the question, say so plainly instead of filling the gap from
   memory; the source repository (`zylon-ai/private-gpt` on GitHub) is the next place to look.
4. **When writing code**, keep to what the pages show: the client is the Anthropic SDK (or any
   Claude-API client) with its base URL set to the PrivateGPT server, and the model name is one
   the user's server has discovered (`GET /v1/models`), not a Claude model id. If the user has a
   server running, checking it directly (`curl http://localhost:8080/v1/models`) beats assuming.

If the network is down the script uses its cache and says so on stderr; tell the user the answer
may be out of date.

## Map of the site

Paths are relative to `https://docs.privategpt.dev`. Confirm details on the page.

| Question | Start at |
|---|---|
| What it is, first run | `/introduction`, `/getting-started/quickstart`, `/getting-started/how-it-works` (startup flow, model discovery, environment variables) |
| Installing | `/installation/package` (Homebrew, uv), `/installation/docker`, `/installation/local` (from source) |
| CLI, settings, profiles, per-model options | `/configuration/cli`, `/configuration/settings`, `/configuration/advanced` |
| Which model server, and its limits | `/providers/overview`, then `/providers/ollama`, `lmstudio`, `llamacpp`, `vllm`, or a cloud gateway page |
| Chat, streaming, token counting | `/api-guide/messages`, `/api-guide/messages-async` |
| Documents: ingest, list, delete, retrieve | `/api-guide/ingestion`, `/api-guide/ingestion-async`, `/storage/vectordb`; reference under `/api-reference/artifacts/` and `/api-reference/primitives/` (search) |
| Tools: built-in, custom, MCP | `/api-guide/tools`, `/tools/web-tools`, `/tools/database-tools`, `/tools/code-execution`; reference under `/api-reference/tools/` |
| Skills and files | `/api-guide/skills`, `/storage/storage`; reference under `/api-reference/skills/`, `/api-reference/files/` |
| Embeddings | `/api-guide/embeddings` |
| Client libraries | `/api-reference/sdks` (Anthropic SDK in Python and TypeScript, LangChain) |
| All endpoints | `/api-reference/api-reference`, or `index --api`, or `openapi.json` |
| Using it from Claude Code, Claude Desktop, Microsoft 365 add-ins, OpenCode | `/integrations/overview` and the page for the client |
| Built-in UI | `/ui/workbench` |
| Tracing | `/observability/observability` |
| Something is failing | `/reference/troubleshooting`, then `search` for the error text |

## Building an application: what to check

A typical application (chat over the user's documents, an agent with tools) touches several
pages. These are the points where an answer from memory most often goes wrong, so confirm each on
its page:

- **Two model servers.** Chat and embeddings are configured separately (see the quickstart and
  the provider page); retrieval needs the embeddings side working.
- **Provider limits.** Tokenizer support, tool calling and structured output differ by provider
  (`/providers/overview` has the comparison). Check before promising a feature on, say, Ollama.
- **Ingestion, then retrieval.** How documents are ingested, how they are addressed afterwards,
  and how a message asks for retrieval with citations are all on the ingestion and tools guides.
- **Sync or async.** Long chats and large ingests have background-job endpoints with status
  polling; choose deliberately.
- **Extra dependencies.** Database and web tools need drivers or a browser installed
  (`/tools/database-tools`, `/tools/web-tools`).
