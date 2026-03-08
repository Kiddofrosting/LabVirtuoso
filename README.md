# 🔬 LabVirtuoso — Kenya Virtual Laboratory Platform

A full-stack virtual laboratory platform aligned to the **Kenya KNEC/CBC Curriculum** (Form 1–4 and University). Built with Flask, MongoDB, Bootstrap 5, and Chart.js.

---

## 🇰🇪 Disciplines & Experiments

| Discipline | Experiments | Level |
|---|---|---|
| ⚛️ **Physics** | Projectile Motion · Simple Pendulum · Ohm's Law · Snell's Law · Photoelectric Effect | Form 1–4 / University |
| 🧪 **Chemistry** | Acid-Base Titration · Electrolysis · Enthalpy of Neutralisation · Rate of Reaction · Molar Mass | Form 1–4 / University |
| 🧬 **Biology** | Osmosis · Photosynthesis · Population Growth · Genetics · Enzyme Activity | Form 1–4 / University |
| 💻 **Computer Science** | Sorting Algorithms · Binary Search · Logic Gates · Network Topology · CPU Scheduling | Form 3–4 / University |
| ⚡ **Electronics** | Diode I-V · RC Circuit · Op-Amp Inverting Amplifier · Rectifier · Transistor Amplifier | Form 4 / University |

---

## 🚀 Quick Start

### 1. Prerequisites
- Python 3.10+
- MongoDB (local: `mongodb://localhost:27017` or MongoDB Atlas)
- MongoDB Compass (optional, for visual DB management)

### 2. Clone & Install

```bash
git clone <repo-url>
cd labvirtuoso
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
pip install -r requirements.txt
```

### 3. Configure Environment

```bash
cp .env.example .env
# Edit .env — set your MONGO_URI and SECRET_KEY
```

`.env` file:
```
FLASK_ENV=development
SECRET_KEY=your-very-secret-key-change-this
MONGO_URI=mongodb://localhost:27017/labvirtuoso
WTF_CSRF_SECRET_KEY=another-csrf-secret
```

### 4. Initialise Database

```bash
python scripts/init_db.py
```

This creates:
- All MongoDB indexes (for fast queries)
- Admin account: `admin@labvirtuoso.ke` / `Admin1234!`
- Demo teacher account: `teacher@labvirtuoso.ke` / `Teacher1234!`

### 5. Run the Application

```bash
python run.py
```

Open: **http://localhost:5000**

---

## 📁 Project Structure

```
labvirtuoso/
├── app/
│   ├── __init__.py              # App factory
│   ├── config.py                # Configuration
│   ├── extensions.py            # Flask extensions
│   ├── models/
│   │   ├── user.py              # User model + auth
│   │   └── submission.py        # Submission model
│   ├── disciplines/
│   │   ├── __init__.py          # Discipline registry
│   │   ├── physics/experiments.py
│   │   ├── chemistry/experiments.py
│   │   ├── biology/experiments.py
│   │   ├── computer_science/experiments.py
│   │   └── electronics/experiments.py
│   ├── routes/
│   │   ├── auth.py              # Login / Register / Logout
│   │   ├── main.py              # Dashboard / Disciplines
│   │   ├── simulations.py       # Lab API + Lab page
│   │   └── analytics.py        # Analytics + Leaderboard API
│   ├── services/
│   │   └── simulation_service.py # Core simulation engine
│   ├── errors/handlers.py
│   └── templates/               # Jinja2 HTML templates
├── static/
│   ├── css/main.css             # All styles
│   └── js/main.js               # Lab engine + Chart.js renderers
├── scripts/
│   └── init_db.py               # DB setup + seed
├── run.py                       # App entry point
├── requirements.txt
└── .env.example
```

---

## 🔒 Security Features

- **Bcrypt** password hashing (Flask-Bcrypt)
- **CSRF protection** on all POST routes (Flask-WTF)
- **Rate limiting**: 10/min login, 5/min register (Flask-Limiter)
- **Role-based access**: registration always assigns `student` role — no privilege escalation
- **`.env` excluded from git** — secrets never committed

---

## 🗄️ MongoDB Compass

Connect Compass to `mongodb://localhost:27017` and explore:
- **`labvirtuoso.users`** — all registered users
- **`labvirtuoso.submissions`** — all experiment submissions with scores
- **`labvirtuoso.simulation_sessions`** — TTL-indexed temporary sessions

---

## 🧪 Adding New Experiments

1. Add a class to the relevant `experiments.py` file with:
   - `name`, `discipline`, `experiment_type`, `difficulty`, `form_level`, `topic`
   - `learning_objectives: List[str]`
   - `get_parameters() -> List[Dict]`
   - `run(params: Dict) -> Dict`
   - `evaluate(submission: Dict, sim_results: Dict) -> Dict`
2. Register it in the `DISCIPLINE_EXPERIMENTS` dict at the bottom of the file
3. Add answer fields in `lab.html` under `answer_fields`
4. Add a Chart.js renderer in `static/js/main.js` under `LabRenderers`

---

## 🎓 Curriculum Alignment

| Kenya Form | Topics Covered |
|---|---|
| Form 1–2 | Ohm's Law, Osmosis, Basic Electrolysis |
| Form 3 | Projectile Motion, Simple Pendulum, Snell's Law, Titration, Rate of Reaction |
| Form 4 | Photoelectric Effect, Thermochemistry, Genetics, Enzyme Activity, Logic Gates |
| University | Population Growth, CPU Scheduling, Network Topology, Op-Amps, Rectifiers, Molar Mass |

---

## 📊 Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python Flask 3.0 |
| Database | MongoDB + Flask-PyMongo |
| Auth | Flask-Login + Flask-Bcrypt |
| Security | Flask-WTF (CSRF) + Flask-Limiter |
| Frontend | Bootstrap 5.3 + Custom CSS |
| Charts | Chart.js 4.4 |
| Fonts | Outfit + JetBrains Mono |

---

*Built for Kenyan students 🇰🇪 — from Nairobi to Mombasa, Kisumu to Nakuru.*
