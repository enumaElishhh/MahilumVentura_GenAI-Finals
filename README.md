
# Lawod – AI Fishing Information Assistant

Lawod is an AI-powered fishing information assistant designed
to help small-scale fishers and coastal communities in the
Philippines understand fishing regulations, closed seasons,
protected marine species, fish maturity references, and
sustainable fishing practices.

The project supports **United Nations Sustainable Development
Goal 14: Life Below Water**, which focuses on conserving and
sustainably using oceans, seas, and marine resources.

## Project Objectives

- Provide accessible fishing and marine conservation information.
- Help users check recorded closed seasons.
- Identify marine animals included in the protected-species dataset.
- Compare fish length with biological maturity references.
- Retrieve relevant information from a curated knowledge base.
- Encourage responsible fishing and verification of regulations.

## Intended Users

- Small-scale fishers
- Coastal communities
- Students and educators
- People interested in marine conservation

## Technologies Used

- Python
- FastAPI
- Google Gemini
- LangChain Google GenAI
- LangGraph
- Pydantic
- HTML
- CSS
- JavaScript
- JSON knowledge datasets

## Project Structure

```text
ds314-chatbot-starter/
│
├── agent/
│   ├── controller.py
│   ├── memory.py
│   ├── prompt.py
│   └── workflow.py
│
├── tools/
│   ├── fishing.py
│   ├── registry.py
│   ├── retrieval.py
│   └── verdict.py
│
├── knowledge/
│   ├── guide.md
│   ├── closures.json
│   ├── protected.json
│   └── sizes.json
│
├── web/
│   ├── index.html
│   ├── chat.js
│   └── style.css
│
├── tests/
│   ├── test_fishing.py
│   └── test_retrieval.py
│
├── main.py
├── requirements.txt
├── .env
└── README.md
```

## Main Features

### 1. Retrieval-Augmented Generation (RAG)

Lawod retrieves relevant passages from its Markdown knowledge
base before generating answers.

The current retrieval implementation uses keyword matching,
normalization, and relevance scoring.

Retrieved passages contain source information to help
ground the chatbot's answers.

### 2. Tool Calling

Lawod registers five tools:

| Tool | Purpose |
|---|---|
| `closed_season` | Checks recorded fishing closures by species and area. |
| `catch_size` | Compares fish length with a maturity reference. |
| `protected_species` | Checks the protected-species dataset. |
| `search_guide` | Retrieves information from the knowledge base. |
| `can_i_catch` | Combines fishing information to produce a conservative verdict. |

### 3. Conversation Memory

Lawod maintains recent conversation history for each browser
session.

The current implementation stores up to ten recent messages
per session.

A new conversation clears the previous conversation history.
Sessions expire after inactivity and memory resets when the
server restarts.

### 4. Agent Workflow

Lawod uses LangGraph to implement a bounded agent workflow:

1. Receive the user's question.
2. Ask the model to decide whether a tool is needed.
3. Execute the selected tool.
4. Return the tool result to the model.
5. Repeat if another action is needed.
6. Generate the final answer.

The workflow limits the number of decisions per request.

### 5. System Prompt and Guardrails

The system prompt defines Lawod's identity, purpose,
audience, response style, tool usage, and safety rules.

The chatbot is instructed not to invent fishing regulations
or interpret missing records as proof that fishing is legal.

## Knowledge Sources

The project currently uses the following source material:

- Philippine Information Agency reports
- Bureau of Fisheries and Aquatic Resources references
- Republic Act 10654
- Republic Act 9147
- Fisheries Administrative Orders
- Food and Agriculture Organization materials
- Fisheries research and maturity studies

The specific URLs and descriptions are recorded in the
knowledge files.

The knowledge base is limited and should not be treated
as a complete legal database.

## Installation

Use Python 3.11 or 3.12.

Open a terminal inside the `ds314-chatbot-starter` folder.

### 1. Create a virtual environment

Windows:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.venv\Scripts\activate
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure the environment

Create a `.env` file in the same folder as `main.py`.

Add:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.1-flash-lite
```

Use your own API key. Never commit it to GitHub.

### 4. Run the application

```bash
python main.py
```

Open:

http://127.0.0.1:8000/

## Testing

Run the tests from the project folder:

```bash
python -m unittest discover -s tests -v
```

Also test the chatbot manually with:

- Questions about closed fishing seasons
- Questions about protected species
- Questions about destructive fishing methods
- Questions about fish maturity
- Follow-up questions that depend on conversation history
- Questions that require more than one tool

Test the application with missing information and unknown
locations to ensure that it does not invent answers.

## Limitations

- The knowledge base does not contain every Philippine fishing regulation.
- Keyword retrieval may miss questions with substantially different wording.
- Biological maturity references are not automatically legal size limits.
- The chatbot may require users to verify local regulations with BFAR.
- Conversation memory is stored in the running server process.
- Memory is not shared across multiple server instances.
- A successful tool call does not guarantee that all applicable legal requirements have been checked.

## Deployment

The application is located in the `ds314-chatbot-starter`
subdirectory of this repository.

For Render, configure the service's Root Directory as:

```text
ds314-chatbot-starter
```

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
python -m uvicorn main:app --host 0.0.0.0 --port $PORT
```

Add the following environment variable in Render:

```text
GEMINI_API_KEY
```

Optionally configure:

```text
GEMINI_MODEL
```

Do not upload `.env` or API keys.




