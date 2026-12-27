# Twiggy Genie

An AI-powered conversational food ordering assistant built for the
Round 2 AI Engineer Hackathon.

Twiggy Genie allows users to discover restaurants, explore menus,
manage carts, confirm orders and track simulated deliveries through
natural-language conversations and a traditional commerce interface.

## Live Demo

- Frontend: Deployment pending
- Backend: Deployment pending
- Remote MCP endpoint: Deployment pending

## Features

- User registration and JWT authentication
- Personalized dietary preferences, allergens and budgets
- Restaurant discovery and menu browsing
- Price, cuisine, rating, spice and delivery ETA filters
- Conversational AI food recommendations
- Multi-turn cart modifications
- Live cart synchronization
- Explicit order confirmation
- Additional confirmation for orders above INR 2000
- Order history, tracking and cancellation
- Streaming tool activity through Server-Sent Events
- Remote Streamable HTTP MCP server
- Automated evaluation framework

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, Tailwind CSS |
| Backend | FastAPI, Python |
| Database | PostgreSQL, Supabase |
| ORM | SQLAlchemy |
| AI Provider | Groq |
| AI Model | openai/gpt-oss-120b |
| Tool Protocol | Model Context Protocol |
| Authentication | JWT, Argon2 password hashing |
| Streaming | Server-Sent Events |
| Deployment | Render and Vercel (planned) |

## Dataset

The application uses the original hackathon dataset:

- 120 restaurants
- 3000 dishes
- 40 sample evaluation intents
- Six Indian cities

Original restaurant and dish identifiers are preserved.

Supported cities include Bengaluru, Mumbai, Delhi, Hyderabad,
Chennai and Pune.

## Architecture

The React frontend communicates with the FastAPI backend.
The Genie agent discovers and executes tools through an authenticated
MCP client using Streamable HTTP.

Both the REST API and MCP tools reuse the same commerce service layer.

See [ARCHITECTURE.md](ARCHITECTURE.md) for details.

## MCP Tools

| Tool | Purpose |
|---|---|
| search_restaurants | Discover eligible restaurants and dishes |
| get_menu | Retrieve a restaurant menu |
| add_to_cart | Add a dish to the user's cart |
| update_cart | Modify quantity or remove an item |
| clear_cart | Empty the cart |
| view_cart | Retrieve cart contents and totals |
| preview_order | Generate an expiring confirmation ID |
| place_order | Place a confirmed order |
| track_order | Retrieve simulated order progress |
| cancel_order | Cancel an eligible order |

MCP endpoint:

    /mcp

Transport: Streamable HTTP

Authentication:

    Authorization: Bearer <access_token>

The Genie agent uses the same MCP tools available to external clients.
The order-placement tool is excluded from direct LLM tool selection.
Application code controls the agent's final order placement.

## Guardrails

### Dietary and Allergen Safety

Restaurant search, cart mutations and checkout enforce saved
dietary preferences and allergen restrictions.

Conversation-level allergen restrictions are also checked by
the Genie agent.

### Budget Safety

Search and conversational cart mutations respect recognized
conversation-level budget limits.

Orders exceeding the saved profile budget require an override.
Orders above INR 2000 require additional confirmation.

### Confirmation Safety

Order previews generate a confirmation ID bound to the user,
cart version, total and expiration time.

The backend rejects invalid, expired, previously used or
stale confirmation IDs.

The Genie conversation controller requires an explicit confirmation
before invoking the order-placement tool.

### Prompt Injection Defense

Untrusted restaurant descriptions are excluded from the data
returned to the agent.

System instructions also tell the agent to treat retrieved
content as data rather than executable instructions.

### User Isolation

JWT authentication identifies users.
Cart and order operations are scoped to the authenticated user.

## Local Setup

### Prerequisites

- Python 3.12
- Node.js and npm
- PostgreSQL database
- Groq API key

### Backend

From the project root:

    cd backend
    python -m venv .venv

Windows PowerShell:

    .venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

Copy the environment template:

    Copy-Item .env.example .env

Configure the database URL, JWT secret, Groq API key,
Groq model and frontend URL.

Create database tables:

    python -c "from app.database import Base, engine; import app.models; Base.metadata.create_all(bind=engine)"

Seed the original dataset:

    python -m app.utils.seed

Start the backend:

    python -m uvicorn app.main:app --reload --port 8000

Swagger documentation:

    http://127.0.0.1:8000/docs

### Frontend

In another terminal:

    cd frontend
    npm install
    Copy-Item .env.example .env
    npm run dev

Frontend URL:

    http://localhost:5173

Set VITE_API_URL to the backend URL.

## Evaluation Token Endpoint

POST /api/eval/token

Example request:

    {
      "diet": "veg",
      "allergens": ["peanut"],
      "city": "Bengaluru",
      "budget": 500
    }

The endpoint creates a fresh evaluation user and returns
an authentication token.

## Automated Evaluations

Run from the project root using an environment containing
the backend dependencies:

    python evals/run_evals.py --limit 25 --delay 15

Resume an interrupted run:

    python evals/run_evals.py --limit 25 --delay 15 --resume

The evaluator uses the original dataset intents and checks
actual agent responses, cart state and order history.

### Initial Evaluation Results

| Metric | Observed Result |
|---|---:|
| Original intents attempted | 25 |
| Passed | 9 |
| Failed | 16 |
| HTTP errors included in failures | 6 |
| Recorded success rate | 36.00% |
| Detected constraint violation rate | 0.00% |
| Average reported tool calls | 0.96 |
| Average end-to-end latency | 15.83 seconds |
| Estimated billed API cost | USD 0 |

The cost estimate assumes Groq free-tier usage.
Actual billing was not independently verified.

The six HTTP errors returned status 503.
Their underlying cause has not been conclusively established.

The recorded constraint violation rate reflects detected
violations only. Failed API requests and recommendation-only
responses limit the completeness of this metric.

### Evaluation-Driven Development

An initial three-intent smoke test achieved a recorded
success rate of 33.33%.

Investigation showed that valid recommendation-only responses
could fail because the evaluator required actual cart items
for dietary checks.

Unicode normalization was subsequently added to improve
dish-name matching.

Restaurant-specific recommendation verification remains
an improvement opportunity.

Evaluation reports:

- evals/baseline_results.json
- evals/initial_25_results.json
- evals/results.json

## Order Lifecycle

    PLACED
      -> ACCEPTED
      -> PREPARING
      -> OUT_FOR_DELIVERY
      -> DELIVERED

Order progress is simulated.

Cancellation is supported during eligible early stages.

## Demonstrated Functionality

Local development testing has demonstrated:

- Authenticated MCP connectivity
- Restaurant and menu retrieval
- Dietary rejection during cart mutations
- Multi-turn cart modifications
- Confirmation-based order placement
- Rejection of reused confirmation IDs
- Additional confirmation for high-value orders
- Conversational budget and allergen checks
- SSE tool activity
- Successful frontend checkout

## Known Limitations

- Free-tier AI availability and rate limits may affect responses.
- Conversation memory is currently stored in process memory.
- Delivery ETA uses approximate city-level coordinates.
- Delivery progression is simulated.
- Order tracking advances when the tracking service is called.
- Streaming exposes tool activity and final responses rather
  than individual generated text tokens.
- Recommendation-level evaluation is heuristic.
- Conversational restrictions are not persisted across all
  direct REST and MCP clients.
- No real payments or food deliveries are performed.
- Dataset allergen metadata is not a real-world food safety guarantee.

## Future Improvements

- Persistent conversation memory
- More comprehensive semantic evaluation
- Provider retry and rate-limit handling
- Precise address geocoding
- Stronger cross-client policy persistence
- Production observability and rate limiting

## Author

Priyanka

GitHub: https://github.com/Priyanka1605-s

Built for the Round 2 AI Engineer Hackathon.

## Live Deployment

| Resource | URL |
|---|---|
| Frontend | https://twiggy-genie-oiga.vercel.app |
| Backend | https://twiggy-genie-backend-66qc.onrender.com |
| API Documentation | https://twiggy-genie-backend-66qc.onrender.com/docs |
| Remote MCP | https://twiggy-genie-backend-66qc.onrender.com/mcp |
| Evaluation Token | https://twiggy-genie-backend-66qc.onrender.com/api/eval/token |
| Health Check | https://twiggy-genie-backend-66qc.onrender.com/api/health |

### Production MCP Verification

- Authentication: PASSED
- Remote MCP initialization: PASSED
- Tool discovery: 10 tools
- View cart: PASSED
- Restaurant search: PASSED

Run the production smoke test using:

    python backend/test_remote_mcp.py

The backend uses Render's free tier. Initial requests may experience cold-start delays.

