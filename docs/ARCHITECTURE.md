# QuoteFlow: architecture and plan

## System
```mermaid
flowchart LR
  U[Visitor / Client] --> F[React + Vite, JSX<br/>Render Static Site]
  F -->|HTTPS /api| B[Django REST Framework<br/>Render Web Service]
  B --> D[(PostgreSQL<br/>Neon)]
  B --> S[(S3-compatible<br/>object storage)]
  B --> A[Gemini API]
  G[GitHub Actions] -->|test, then deploy| B
```

## Data model
```mermaid
erDiagram
  USER ||--o{ QUOTE_REQUEST : submits
  SERVICE ||--o{ QUOTE_REQUEST : categorizes
  QUOTE_REQUEST ||--o| ESTIMATE : has
  QUOTE_REQUEST ||--o| PROJECT : becomes
  PROJECT ||--o{ MILESTONE : tracks
  PROJECT ||--o{ MESSAGE : contains
  PROJECT ||--o{ ATTACHMENT : stores
```

## Schedule (about 10 hours per week)
```mermaid
gantt
  dateFormat YYYY-MM-DD
  section Backend
  Setup, auth, first deploy :a1, 2026-12-21, 2w
  Quotes and projects API   :a2, after a1, 1w
  Storage and AI            :a3, after a2, 2w
  section Frontend
  React app                 :a4, after a3, 2w
  section Release
  Security, polish, launch  :a5, after a4, 1w
```
