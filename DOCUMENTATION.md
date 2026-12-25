# Lawod – AI Fishing Information Assistant
## Project Documentation

## 1. Project Overview

Lawod is an AI-powered fishing information assistant intended to help small-scale fishers, coastal communities, students, and other interested users understand fishing regulations and marine conservation in the Philippines.

The system answers questions about recorded fishing closed seasons, protected marine species, biological fish maturity references, and sustainable fishing practices. It combines a Google Gemini language model with application-defined tools and a curated local knowledge base.

The project supports **United Nations Sustainable Development Goal 14: Life Below Water**, which promotes the conservation and sustainable use of oceans, seas, and marine resources.

Lawod is an informational assistant. Its records are limited and do not replace official advice or confirmation from the Bureau of Fisheries and Aquatic Resources (BFAR) or the relevant local government office.

## 2. Project Objectives

- Make selected fishing and marine conservation information easier to access.
- Check whether a species and area appear in the available closed-season records.
- Check whether an animal appears in the project's protected-species dataset.
- Compare a fish's length with an available biological maturity reference.
- Retrieve relevant passages from the project's fishing guide.
- Combine available evidence into a conservative fishing-related verdict.
- Encourage responsible fishing and verification of applicable regulations.

## 3. Intended Users

- Small-scale fishers
- Coastal communities
- Students and educators
- People interested in fisheries and marine conservation

## 4. Main Features

### 4.1 AI conversational interface

Users interact with Lawod through a browser-based chat page. The page sends messages to the FastAPI backend, displays the assistant's responses, restores recent messages for the browser session, and provides a New conversation control.

The application also includes a terminal interface in `chat.py`, which can be run separately.

### 4.2 Tool calling

Lawod uses Google Gemini tool calling to select application functions when a question requires structured information. The model proposes a tool call; the Python workflow validates and executes it. Tool results are then returned to the model so it can formulate a response.

The registered tools are:

| Tool | Purpose |
|---|---|
| `closed_season` | Checks the project's recorded closed-season information for a species, area, and date. |
| `catch_size` | Compares a supplied fish length in centimeters with a biological maturity reference. |
| `protected_species` | Checks whether an animal appears in the available protected-species list. |
| `search_guide` | Retrieves relevant sections from the Markdown fishing guide. |
| `can_i_catch` | Combines available checks to produce a conservative YES, NO, ASK, or UNKNOWN verdict. |

### 4.3 Retrieval-Augmented Generation (RAG)

Lawod has a lightweight, keyword-based retrieval system in `tools/retrieval.py`. It reads Markdown files in the `knowledge/` directory, separates content into heading-based sections, normalizes query terms, applies synonym and simple plural handling, and scores passages based on word overlap.

Title matches receive more weight than body matches. The system returns up to three relevant passages, including their title, source, filename, and relevance score.

This is a lexical retrieval approach. It does not use embeddings, a vector database, or semantic vector search.

### 4.4 Conservative fishing verdict

The `can_i_catch` tool combines the available fishing records and applies conservative decision rules. It checks for destructive fishing methods, protected-species records, required location information, species coverage, closed seasons, and applicable gear information.

The tool can return:

- **YES** – The code is designed not to return this verdict with the current knowledge base.
- **NO** – A recorded restriction or prohibited method is identified.
- **ASK** – Required information is missing.
- **UNKNOWN** – The available records cannot establish whether the activity is permitted.

A missing record is not treated as proof that fishing is allowed. A biological maturity reference is also not treated as a legal minimum catch size.

### 4.5 Conversation memory

The browser session is identified through an HTTP-only cookie named `ds314_session`. Conversation messages are stored in server memory.

Current memory behavior:

- Stores recent user and assistant messages.
- Keeps up to ten message entries in each conversation history.
- Expires inactive sessions after one hour.
- Supports up to 100 active sessions; when the limit is reached, the least recently active session is removed.
- The New conversation control resets the current session history.
- Memory is held in the running server process and is lost when the server restarts.

This is short-term session memory, not a persistent database or long-term user profile.

### 4.6 Bounded agent workflow

The LangGraph workflow in `agent/workflow.py` follows a bounded decide-and-execute cycle:

1. Receive the user's question and recent conversation history.
2. Send the request, history, and current tool observations to the model.
3. If the model returns a tool call, validate its arguments and execute the tool.
4. Add the tool result to the workflow observations.
5. Ask the model to decide what to do next.
6. Return the final answer when the model responds without another tool call, or when the decision limit is reached.

The workflow allows up to four model decisions per request. It executes the first tool call returned in each decision. Tool results are limited to 4,000 serialized characters, and the final answer is limited to 4,000 characters.

## 5. System Architecture

The application is organized into four main layers:

1. **Presentation layer – `web/`**: HTML, CSS, and JavaScript provide the browser chat interface.
2. **API layer – `main.py`**: FastAPI serves the page and handles session, reset, and chat requests.
3. **Agent layer – `agent/`**: LangGraph coordinates model decisions, tool execution, prompts, and conversation memory.
4. **Tool and knowledge layer – `tools/` and `knowledge/`**: Python functions validate and process fishing information, while JSON and Markdown files provide the local records.

### Request flow

```text
User
 |
 v
Browser chat interface (web/)
 |
 v
FastAPI endpoints (main.py)
 |
 v
Agent workflow (agent/workflow.py)
 |
 +----> Gemini model (agent/controller.py)
 |             |
 |             v
 |       Select tool or answer
 |
 +----> Tool registry (tools/registry.py)
               |
       +-------+--------+----------------+
       |                |                |
       v                v                v
 Fishing tools     Guide retrieval   Verdict tool
       |                |                |
       +----------------+----------------+
                        |
                        v
                Knowledge files
                        |
                        v
               Tool observations
                        |
                        v
                 Gemini response
                        |
                        v
                 Browser displays
```

## 6. Technology Stack

| Technology | Role in the project |
|---|---|
| Python | Main programming language and application logic |
| FastAPI | Backend API and web application server |
| Uvicorn | ASGI server used to run the application |
| Google Gemini | Language model used for response generation and tool selection |
| LangChain Google GenAI | Connects the application to the Gemini model |
| LangGraph | Controls the agent's decision and tool-execution workflow |
| Pydantic | Defines and validates tool inputs and chat requests |
| HTML | Structure of the chat interface |
| CSS | Interface styling |
| JavaScript | Sends chat requests and updates the browser interface |
| JSON | Stores structured fishing records |
| Markdown | Stores searchable guide content |
| python-dotenv | Loads configuration from the `.env` file |

## 7. Project Structure

```text
MahilumVentura_GenAI-Finals/
├── agent/
│   ├── __init__.py
│   ├── controller.py
│   ├── memory.py
│   ├── prompt.py
│   └── workflow.py
├── knowledge/
│   ├── closures.json
│   ├── guide.md
│   ├── protected.json
│   └── sizes.json
├── tools/
│   ├── __init__.py
│   ├── fishing.py
│   ├── registry.py
│   ├── retrieval.py
│   └── verdict.py
├── web/
│   ├── chat.js
│   ├── index.html
│   └── style.css
├── chat.py
├── main.py
├── requirements.txt
└── README.md
```

### Important files

| File | Description |
|---|---|
| `main.py` | Creates the FastAPI application and defines the browser API endpoints. |
| `chat.py` | Provides the command-line chat interface. |
| `agent/controller.py` | Configures Gemini and interprets model responses and tool calls. |
| `agent/prompt.py` | Defines Lawod's identity, tool instructions, evidence rules, and response behavior. |
| `agent/workflow.py` | Builds and runs the LangGraph agent workflow. |
| `agent/memory.py` | Manages recent conversation messages and browser sessions. |
| `tools/registry.py` | Defines the available tools and their Pydantic input schemas. |
| `tools/fishing.py` | Implements closed-season, fish-size, and protected-species checks. |
| `tools/retrieval.py` | Searches the Markdown knowledge base using keyword relevance. |
| `tools/verdict.py` | Combines fishing checks and applies conservative verdict rules. |
| `knowledge/closures.json` | Structured records for selected closed seasons and areas. |
| `knowledge/protected.json` | Structured protected-species records and references. |
| `knowledge/sizes.json` | Biological maturity references for selected fish species. |
| `knowledge/guide.md` | Searchable information about fishing practices and marine conservation. |
| `web/index.html` | Main browser interface. |
| `web/chat.js` | Handles chat submission, session restoration, and conversation reset. |
| `web/style.css` | Styles the browser interface. |
| `requirements.txt` | Lists the Python dependencies and pinned versions. |

## 8. Knowledge Base and Sources

The system uses four local knowledge files:

- **closures.json** – Stores selected closure zones, aliases, covered species, closure periods, orders, and source references.
- **protected.json** – Stores selected protected animals, aliases, legal references, and sources.
- **sizes.json** – Stores biological maturity reference values, their basis, and sources.
- **guide.md** – Stores explanatory material organized under Markdown headings, with source information.

The repository's guide references materials such as the Philippine Information Agency, BFAR, Republic Act 10654, and the Food and Agriculture Organization. Specific source URLs and descriptions are recorded in the knowledge files.

The datasets cover selected information only. Users should verify current rules, local ordinances, exemptions, and other applicable requirements with BFAR or the relevant municipal agriculture office.

## 9. Installation and Setup

### Requirements

- Python 3.11 or 3.12 is recommended by the project setup instructions.
- Internet connection for requests to the Gemini API.
- A valid Google Gemini API key.

### Step 1: Clone the repository

```bash
git clone https://github.com/enumaElishhh/MahilumVentura_GenAI-Finals.git
cd MahilumVentura_GenAI-Finals
```

### Step 2: Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this for the current terminal process and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.venv\Scripts\Activate.ps1
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the Gemini API key

Create a file named `.env` in the repository root, alongside `main.py`.

Add the following configuration:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
```

Replace the placeholder with your own API key. Do not commit the `.env` file or expose the key in screenshots, source code, or public repositories.

### Step 5: Run the browser application

```bash
python main.py
```

Open the following address in a browser:

`http://127.0.0.1:8000/`

The application can also be started with Uvicorn:

```bash
python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

### Optional: Run the terminal interface

```bash
python chat.py
```

Terminal commands:

| Command | Action |
|---|---|
| `/new` | Starts a new conversation and clears the current terminal history. |
| `/help` | Displays available commands. |
| `/exit` | Ends the terminal session. |

## 10. Using the Browser Application

1. Start the application using `python main.py`.
2. Open `http://127.0.0.1:8000/`.
3. Wait for the status message to indicate that the application is ready.
4. Enter a fishing or marine conservation question in the message field.
5. Select **Send** and wait for the response.
6. Continue asking follow-up questions when additional context is needed.
7. Select **New conversation** to clear the current browser conversation.

The browser displays a status message when a reply is received or when tools are reported by the backend. The backend's `tools` result records tool names whose observations were added during the workflow.

## 11. Testing and Validation Guide

The following are recommended manual test cases for validating the current application. They are test scenarios, not a claim that automated tests have already been run.

| Test area | Example test question or action | Expected behavior |
|---|---|---|
| General guide retrieval | "Why are closed seasons important?" | Lawod should retrieve relevant guide content and explain the topic. |
| Closed-season lookup | Ask about the sardine closed season in an area covered by the dataset. | The tool should return the matching record and indicate whether the queried date falls within its period. |
| Protected species | "Is a pawikan included in the protected-species records?" | The protected-species tool should check the available list and return its recorded status. |
| Fish maturity | Ask to compare a fish's length with its maturity reference. | The tool should return the reference when available and explain that it is not automatically a legal size limit. |
| Fishing verdict | "Can I catch [species] in [area] using [gear]?" | Lawod should use the verdict tool and return a conservative result based on available records. |
| Missing location | Ask whether a species can be caught without specifying an area. | Lawod should request the missing location or return the tool's applicable uncertainty. |
| Unknown species or area | Ask about a species or location not covered by the records. | Lawod should explain that the available data is insufficient rather than treating missing data as permission. |
| Follow-up context | Provide an area and gear, then ask a follow-up question referring to those details. | Lawod should use relevant recent conversation history when deciding what information to pass to a tool. |
| New conversation | Send messages, then select **New conversation**. | The browser should clear the displayed conversation and start a fresh session. |
| Empty input | Submit the chat form without a message. | The required field should prevent an empty submission. |
| Model configuration | Temporarily test without a configured API key in a safe local environment. | The interface should indicate that configuration is incomplete; the model should not be expected to answer normally. |

### Important implementation note about testing

The repository root currently contains no `tests/` directory or automated test files. The table above is therefore a manual validation plan. Automated unit and integration tests should be added if required by the project rubric.

## 12. Limitations

- The knowledge base contains selected records and is not a complete database of Philippine fisheries laws and local ordinances.
- Keyword-based retrieval can miss relevant passages when users use substantially different wording.
- The system does not use vector embeddings or a vector database.
- The Gemini model depends on API availability, network connectivity, valid credentials, and configured model access.
- The verdict tool deliberately does not return an automatic YES with the current records.
- A fish's biological maturity reference is not necessarily a legal minimum catch size.
- Absence from the protected-species list does not prove that an animal is unprotected.
- Absence of a closed-season record does not prove that fishing is permitted.
- Conversation memory is temporary, stored in server memory, and cleared when the server restarts.
- Session memory is not shared across multiple server instances.
- The current application does not provide user accounts or persistent database storage.
- A successful tool execution does not guarantee that every legal requirement has been checked.

## 13. Security and Responsible Use

- Keep the Gemini API key in the local `.env` file or the deployment platform's environment configuration.
- Do not commit API keys or other secrets to source control.
- The browser session cookie is configured as HTTP-only and uses SameSite strict behavior; the Secure flag is enabled for HTTPS or when the Render environment variable is set to `true`.
- The backend validates chat input and tool arguments using Pydantic.
- The browser inserts chat messages as text rather than interpreting them as HTML.
- Before exposing the service publicly, add appropriate request limits, access controls, monitoring, and production security configuration.
- Do not use Lawod as the sole authority for decisions involving fishing permits, legal compliance, or protected species.

## 14. Future Improvements

Possible improvements include:

- Expand and regularly verify the fisheries knowledge base using authoritative sources.
- Add automated tests for fishing tools, retrieval, verdict rules, API endpoints, and conversation memory.
- Improve retrieval with more robust semantic search if needed.
- Add clearer source display and dates for retrieved information.
- Add rate limiting and stronger production access controls.
- Consider persistent storage if conversations must survive server restarts.
- Improve error reporting and operational logging without exposing API keys or sensitive data.
- Add a clear way for users to report outdated or incomplete information.

## 15. Project Alignment

Lawod contributes to **UN Sustainable Development Goal 14: Life Below Water** by making selected fisheries and marine conservation information more accessible. By explaining closed seasons, protected species, maturity references, and sustainable fishing practices, the project aims to encourage informed decisions and responsible use of marine resources.

---

**Repository:** https://github.com/enumaElishhh/MahilumVentura_GenAI-Finals

**Project:** Lawod – AI Fishing Information Assistant
