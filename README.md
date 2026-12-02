# AI Education Platform

A personalised AI education and engineering workspace powered by OpenAI's GPT-6.2 (Astra), integrating AI through the OpenAI API to design individual curricula, support technical education and guide practical software engineering projects.

## Why I started this project

I've spent several years developing my software engineering skills independently. One of the challenges with self-directed learning is knowing what to learn next, particularly when your practical experience doesn't necessarily follow a traditional educational path.

I wanted to build something that could understand my existing knowledge, identify gaps and design an education around the type of engineer I want to become.

Rather than following a predetermined course, the idea is to have an AI professor responsible for designing, delivering and adapting an individual education.

## Meet Astra

Astra, powered by OpenAI's GPT-6.2, is the AI professor at the centre of the platform.

His responsibilities include:

- Understanding the learner's existing knowledge and career objectives.
- Designing personalised curricula.
- Identifying gaps in technical knowledge.
- Teaching engineering theory and professional mindset.
- Designing meaningful practical projects.
- Assessing understanding and practical application.
- Adapting future education based on demonstrated progress.

Astra is instructed to distinguish between independent work, guided work and AI-assisted development. Completing a project with AI assistance should not automatically be considered evidence of understanding.

## OpenAI API integration

One of the technical objectives of this project is to explore how a commercial language model can operate as a specialised agent within a larger software application.

Rather than building a standalone chatbot, the platform integrates AI into its educational workflows, with the application responsible for managing persistent data, educational context and background processes.

The integration demonstrates:

- Server-side OpenAI API integration.
- Configurable model selection.
- Specialised agent instructions.
- Structured AI-generated curricula.
- Persistent conversation history.
- Learner-specific context management.
- Background AI generation jobs.
- Job progress tracking and interrupted-job recovery.
- Environment-based API credential management.
- Separation of AI responsibilities from application and database logic.

The model provider is separated from the educational services, allowing the application to evolve without tightly coupling its business logic to a particular model.

## Personalised curriculum

Each curriculum is generated around the learner's profile, interests, competencies and professional ambitions.

Every level contains:

- Technical learning topics.
- Professional mindset topics.
- Learning objectives.
- Assessment criteria.
- Practical application requirements.
- A meaningful software engineering project.

Projects are intended to solve genuine problems and produce usable software rather than disposable tutorial applications.

The longer-term educational design allows Astra to generate subsequent curriculum levels using the learner's accumulated educational record.

## Learning resources

A separate learning assistant is responsible for discovering and verifying educational resources relevant to individual curriculum topics.

The platform supports:

- Learning resource discovery.
- Resource verification and selection.
- Mandatory and optional learning materials.
- Resource progress tracking.
- Background discovery jobs.

Separating resource discovery from curriculum generation means the professor can concentrate on educational planning without inventing resource URLs.

## Engineering mentorship

The intended mentoring workflow follows three phases:

1. **Teach and understand** — introduce the relevant theory and assess the learner's understanding.
2. **Build** — apply that knowledge within a practical software engineering project.
3. **Debrief** — review progress, identify knowledge gaps and establish objectives for the next session.

The aim is to develop independent engineering ability without unnecessarily restricting practical development when knowledge gaps exist.

## Learning progression

The educational framework distinguishes between four important milestones:

- Learning resources completed.
- Theory taught.
- Understanding demonstrated.
- Knowledge applied within a project.

Watching a tutorial or following instructions is not treated as equivalent to mastering a subject.

The professor's instructions also cover learning diaries, competency assessment, curriculum adaptation and progression requirements.

## Technical architecture

The application uses a React frontend, a FastAPI backend and a MySQL database, with OpenAI providing the language model capabilities.

The backend separates AI model integration, educational instructions, curriculum generation, resource discovery and database operations into individual modules.

Persistent storage is used to retain learner profiles, conversations, curricula, project information and background job records.

Curriculum generation and resource discovery have job tracking and interrupted-job recovery mechanisms.

## Technology stack

- Python
- FastAPI
- React
- TypeScript
- MySQL
- OpenAI GPT-6.2 (Astra)
- OpenAI API
- Vite

## Project structure

```text
ai-education-platform/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── astra.py
│   │   ├── academy.py
│   │   ├── professor_instructions.py
│   │   ├── curriculum_service.py
│   │   ├── curriculum_repository.py
│   │   ├── learning_assistant.py
│   │   ├── resource_service.py
│   │   ├── resource_search.py
│   │   ├── resource_verification.py
│   │   ├── model_provider.py
│   │   └── database.py
│   ├── sql/
│   │   └── schema.sql
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── hooks/
│   │   ├── services/
│   │   └── styles/
│   └── package.json
├── .gitignore
└── README.md
```

## Getting started

### Requirements

- Python 3.11 or later
- Node.js 22.12 or later
- MySQL
- OpenAI API access

### Clone the repository

```bash
git clone https://github.com/joeelliott87uk/ai-education-platform.git
cd ai-education-platform
```

### Backend setup

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Or on macOS/Linux:

```bash
source .venv/bin/activate
```

Install the dependencies:

```bash
python -m pip install -r requirements.txt
```

### Environment configuration

Create a MySQL database and a `.env` file inside the backend directory.

```env
AI_PROVIDER=openai
AI_MODEL=your_model_name
OPENAI_API_KEY=your_api_key
AI_DEFAULT_MODE=mentor

DB_HOST=localhost
DB_PORT=3306
DB_NAME=ai_workshop
DB_USER=your_database_user
DB_PASSWORD=your_database_password
```

Replace the placeholder values with your own configuration, using an API model identifier available to your OpenAI account.

Environment files are excluded from version control.

### Initialise the database

```bash
python -m app.init_db
```

### Start the backend

```bash
python -m uvicorn app.main:app --reload
```

API documentation is available at:

http://localhost:8000/docs

### Frontend setup

Open a separate terminal from the repository root:

```bash
cd frontend
npm install
npm run dev
```

Open the application at:

http://localhost:5173

## Current development status

The platform is under active development.

Implemented functionality includes:

- Learner profile management.
- OpenAI API integration.
- Personalised curriculum generation.
- Curriculum generation progress tracking.
- Learning resource discovery and verification.
- Learning resource progress tracking.
- Persistent AI conversations.
- Project management foundations.
- Interrupted background job recovery.

Further development will focus on interactive teaching sessions, evidence-based assessment, competency tracking, practical project mentorship and continuous curriculum adaptation.

## Development approach

This project is being developed through independent research, practical experimentation and AI-assisted software engineering.

I'm also using the platform as a learner myself, which gives me the opportunity to evaluate its educational approach while continuing to develop the software.

## Author

Joe Elliott

AI engineering, software development and independent research.
