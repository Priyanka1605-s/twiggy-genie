# Twiggy Genie Architecture

## System Overview

    React Frontend
          |
    FastAPI REST API
          |
    Genie AI Agent <--> Groq LLM
          |
    Authenticated MCP Client
          |
    Streamable HTTP MCP Server
          |
    Shared Commerce Services
          |
    Deterministic Guardrails
          |
    PostgreSQL / Supabase

External MCP clients can also connect directly to the MCP server.

## Components

| Component | Responsibility |
|---|---|
| React | Chat, restaurants, cart, profile and orders |
| FastAPI | REST endpoints and authentication |
| Genie | Natural-language understanding and orchestration |
| Groq | LLM inference |
| MCP | Typed commerce tools |
| SQLAlchemy | Database access |
| PostgreSQL | Persistent commerce data |

## Database Entities

- User
- Restaurant
- Dish
- CartItem
- Order
- Confirmation

## Order Confirmation Flow

    Cart -> Preview -> Confirmation ID
         -> Explicit user approval
         -> Additional approval if above INR 2000
         -> Backend validation
         -> Order placement

Confirmation IDs are bound to the authenticated user,
cart version, total and expiration time.

The LLM cannot directly select the place_order tool.
The application controller handles final confirmation.

## Guardrails

- Server-side dietary validation
- Allergen validation
- Restaurant availability checks
- Conversation-level budget checks
- Explicit order confirmation
- Single-use confirmation IDs
- User-scoped cart and order operations
- Exclusion of untrusted restaurant descriptions

## Deployment

    Browser
       |
    Vercel Frontend
       |
    Render FastAPI Backend
       |              |
    Supabase       Groq API

The Render backend exposes both REST and MCP endpoints.

## Engineering Tradeoffs

- Conversation memory is stored in process memory.
- Delivery ETA uses approximate geographic coordinates.
- Delivery progress is simulated.
- Tool result compaction reduces LLM context usage.
- SSE provides live tool activity and final responses.
- Recommendation-level evaluation remains heuristic.
- Free-tier provider availability can affect reliability.

The application is a hackathon prototype and does not
process real payments or deliveries.
