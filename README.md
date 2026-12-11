# Group-Trip-Itinerary-Planner
A real-time, collaborative travel planning platform and AI agent skill package featuring consensus destination voting, itinerary planning, and transparent budget splitting.

**Live Demo:** `https://rimshialam08-design.github.io/Group-Trip-Itinerary-Planner/`

# OOmechala: Intelligent Group Trip Planner

### 📌 Overview
Planning group travel is traditionally plagued by decision fatigue, scattered chat threads, and messy expense ledgers. **OOmechala** acts as a centralized workspace where groups can explore trip rooms, rank destinations with budget awareness, review itineraries, and split expenses clearly.

### ✨ Core Features
- **Multi-Page Web Workspace:** Includes a Dashboard (`index.html`), Trip Room (`trip-room.html`), Trip Voting & Itinerary (`voting.html`), and Budget & Discovery (`budget.html`) linked together with responsive navigation.
- **Consensus Destination Voting (`scripts/vote_ranker.py`):** Ranks destinations using weighted preference scores while flagging budget-cap mismatches and warnings.
- **Transparent Expense Settlement (`scripts/budget_split.py`):** Computes each member's total paid, fair share, net balance, and minimum peer-to-peer transfers needed to settle up.
- **Agensi.io Agent Skill (`SKILL.md`):** Packaged with executable Python scripts so AI agents can run destination ranking and group budget splitting directly.

### 🛠️ Technical Stack
- **Frontend:** HTML5, Tailwind CSS, Vanilla JavaScript
- **Agent & CLI Scripts:** Python 3 (`scripts/vote_ranker.py`, `scripts/budget_split.py`), `SKILL.md`
- **Hosting:** GitHub Pages

### 🚀 Getting Started

**Prerequisites**
- Python 3.9+
- A modern web browser

**Run the Web App Locally**
```bash
cd Group-Trip-Itinerary-Planner
python -m http.server 8000
