---
id: 1
title: Project Constitution
stage: constitution
date: 2025-12-17
surface: agent
model: gpt-4o
feature: none
branch: main
user: default_user
command: /sp.constitution
labels: ["constitution", "ai-rag", "book-chatbot", "principles"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
 - C:\\Users\\Acer\\Desktop\\new\\backend\\.specify\\memory\\constitution.md
tests:
 - none
---

## Prompt

```
/sp.constitution Project: AI-Spec-Driven Book with Embedded RAG Chatbot

Core principles:
- Faithfulness: All chatbot responses must strictly derive from the book content
- Context-first reasoning: Answers are generated only after successful retrieval
- Transparency: Responses reference the originating chapter or section
- Non-hallucination: The system must explicitly state when information is not present
- Developer clarity: Architecture and behavior must be reproducible and well-documented

Key standards:
- Retrieval method: Vector-based semantic search using Qdrant Cloud
- Backend framework: FastAPI with async request handling
- LLM integration: OpenAI Agents / ChatKit SDK with system-level guardrails
- Database: Neon Serverless Postgres for chat sessions and logs
- Frontend: Embedded chatbot inside Docusaurus static site
- Answer constraint: If no relevant context is retrieved, respond with:
  "This information is not available in the book."

Selected-text mode:
- When user provides highlighted text, the chatbot must:
  - Restrict retrieval to that text only
  - Ignore all other book content
  - Avoid external knowledge completely

Constraints:
- No external web browsing
- No training data assumptions
- No speculative answers
- Maximum response verbosity: concise, explanatory, book-aligned
- Latency target: under 3 seconds per response

Success criteria:
- 100% answers traceable to retrieved content
- Zero hallucinated facts
- Accurate responses for both full-book and selected-text queries
- Seamless chatbot experience within the published Docusaurus site
- Clear architectural documentation and reproducibility
```

## Response snapshot

The constitution for the AI-Spec-Driven Book with Embedded RAG Chatbot project has been created. The document establishes six core principles: Faithfulness, Context-First Reasoning, Transparency, Non-Hallucination, Developer Clarity, and Retrieval Accuracy. These principles emphasize the importance of deriving responses strictly from book content, using successful retrieval as the basis for answers, referencing source materials, avoiding hallucinations, maintaining clear documentation, and ensuring precise retrieval.

The constitution also outlines technology stack requirements, constraints, and performance standards, including the use of FastAPI, OpenAI agents, Neon Serverless Postgres, and Docusaurus. It defines a selected-text mode that restricts retrieval to highlighted text only.

Additionally, the document specifies development workflows, code review requirements, quality gates, and testing disciplines to ensure compliance with the established principles. The governance section details amendment procedures, versioning policies, and compliance review expectations.

## Outcome

- ✅ Impact: Created comprehensive project constitution with 6 core principles and governance structure
- 🧪 Tests: none 
- 📁 Files: Updated .specify/memory/constitution.md with project-specific constitution
- 🔁 Next prompts: Ready to proceed with project implementation following established principles
- 🧠 Reflection: Constitution establishes clear boundaries and expectations for the AI-RAG project, ensuring faithfulness to source material and preventing hallucinations.

## Evaluation notes (flywheel)

- Failure modes observed: none
- Graders run and results (PASS/FAIL): N/A
- Prompt variant (if applicable): N/A
- Next experiment (smallest change to try): Begin implementing RAG system according to constitution principles