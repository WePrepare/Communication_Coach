# M17 · Communication Coach

For a student who knows the answer but struggles to say it. It lays each spoken answer on a timeline (words, pauses, fillers, key points), finds the one habit that costs the student most, and gives short spoken drills for it.

Everything it reports is counted in code from the student's own transcript and timing. A model only phrases the feedback, and only from numbered facts. Nothing it produces is a score. It coaches one thing first and at most two more, each quoting the student.

| | |
|---|---|
| Ports | API 8117 · web 5217 |
| Route | `/v1/coach/...` |
| Standalone | Yes. Every other module is optional |
| Rules and spec | [CLAUDE.md](CLAUDE.md) |
| Status | [plan_in_depth/M17_TODO.md](plan_in_depth/M17_TODO.md) |

## Run

Python 3.11+ and Node 22.

```bash
./start_coach.sh
cd Frontend && npm install && npm run dev
```

The API is at http://127.0.0.1:8117 (`/health`, `/v1/deps`, `/docs`) and the web app at http://localhost:5217/coach.

## Test

```bash
cd Backend && python -m pytest -q
cd Frontend && npm test
```

## Layout

| Path | What |
|---|---|
| `Backend/backend_M17_Communication_Coach/` | API |
| `Frontend/frontend_M17_Communication_Coach/` | Screens (exports `m17Routes`) |
| `_proposed_core/` | `ai_core.speech` and a migration note for M06 and M20 |
| `patches/` | The M06 and M20 senders that post answers to M17 |
