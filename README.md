# 🏝️ Survivor Strategy Service

A Python service for analyzing Survivor game dynamics — track alliances, manage immunity idols, and get strategic vote recommendations.

## Features

- **Alliance Tracker** — map relationships and loyalty scores between castaways
- **Idol Manager** — track hidden immunity idols (found, played, expired)
- **Tribal Council Simulator** — predict vote outcomes based on current alliances
- **Threat Assessment** — rank castaways by physical, strategic, and social threat levels

## Setup

```bash
pip install -r requirements.txt
```

## Running

```bash
python main.py
```

## Tests

```bash
pytest
```

## Architecture

- `main.py` — entry point, starts the strategy service
- `survivor/` — core game logic
  - `alliances.py` — alliance tracking and loyalty scoring
  - `idols.py` — immunity idol management
  - `tribal.py` — tribal council vote simulation
  - `threats.py` — threat level assessment
- `tests/` — pytest test suite
