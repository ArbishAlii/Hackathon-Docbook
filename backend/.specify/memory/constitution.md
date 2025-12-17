<!--
Sync Impact Report:
- Version change: 0.0.0 -> 1.0.0
- Modified principles: All principles changed from template defaults to project-specific
- Added sections: Core Principles (specific to AI-RAG project), Additional Constraints and Performance Standards, Development Workflow
- Removed sections: Template examples
- Templates requiring updates: ✅ .specify/templates/plan-template.md, ✅ .specify/templates/spec-template.md, ✅ .specify/templates/tasks-template.md
- Follow-up TODOs: None
-->

# AI-Spec-Driven Book with Embedded RAG Chatbot Constitution

## Core Principles

### I. Faithfulness
All chatbot responses must strictly derive from the book content. The system must never generate information that isn't rooted in the provided documents, ensuring accuracy and reliability of responses.

### II. Context-First Reasoning
Answers are generated only after successful retrieval from the book content. No generative responses without verified source material first being identified and validated.

### III. Transparency
Responses must reference the originating chapter or section from which information is derived. Users must be able to trace every response back to its source document.

### IV. Non-Hallucination
The system must explicitly state when information is not present in the book content. If no relevant context is retrieved, respond with: "This information is not available in the book."

### V. Developer Clarity
Architecture and behavior must be reproducible and well-documented. Code, infrastructure, and processes must be clearly explained so any developer can understand, maintain, and extend the system.

### VI. Retrieval Accuracy
Vector-based semantic search using Qdrant Cloud must be the primary method for information retrieval. The retrieval mechanism must prioritize precision and relevance over speed.

## Additional Constraints and Performance Standards

Technology Stack:
- Backend framework: FastAPI with async request handling
- LLM integration: OpenAI Agents / ChatKit SDK with system-level guardrails
- Database: Neon Serverless Postgres for chat sessions and logs
- Frontend: Embedded chatbot inside Docusaurus static site

Constraints:
- No external web browsing
- No training data assumptions
- No speculative answers
- Maximum response verbosity: concise, explanatory, book-aligned
- Latency target: under 3 seconds per response

Selected-text Mode:
- When user provides highlighted text, the chatbot must restrict retrieval to that text only
- All other book content must be ignored in selected-text mode
- External knowledge must be completely avoided in selected-text mode

## Development Workflow

Code Reviews:
- All pull requests must verify compliance with the constitution principles
- At minimum two reviewers must approve changes affecting core principles
- Special attention required for changes to retrieval or response generation logic

Quality Gates:
- Unit tests must cover all retrieval and response generation pathways
- Integration tests required for database interactions and LLM API calls
- Performance tests to ensure response times meet latency targets
- Accuracy tests to validate that responses maintain faithfulness to source material

Testing Discipline:
- Test-first approach for all new functionality
- Specific test cases for non-hallucination requirements
- Verification that selected-text mode properly restricts context scope

## Governance

This constitution supersedes all other development practices for this project. The principles contained herein are non-negotiable and must be preserved in all implementations and modifications.

Amendment Procedure:
- Constitutional amendments require explicit documentation of rationale
- Changes to core principles require team consensus and formal approval
- Amendments must include a migration plan for any affected code or infrastructure

Versioning Policy:
- MAJOR: Changes to core principles that affect system behavior
- MINOR: Addition of new compliance requirements or workflow changes
- PATCH: Clarifications, documentation updates, typo fixes

Compliance Reviews:
- Regular audits to ensure adherence to all principles
- Metrics collected on response accuracy and hallucination detection
- Monitoring of retrieval precision and latency performance

**Version**: 1.0.0 | **Ratified**: 2025-06-13 | **Last Amended**: 2025-12-17
