"""Discipline Registry — maps discipline names to experiment classes"""
from app.disciplines.physics.experiments import PHYSICS_EXPERIMENTS
from app.disciplines.chemistry.experiments import CHEMISTRY_EXPERIMENTS
from app.disciplines.biology.experiments import BIOLOGY_EXPERIMENTS
from app.disciplines.computer_science.experiments import COMPUTER_SCIENCE_EXPERIMENTS
from app.disciplines.electronics.experiments import ELECTRONICS_EXPERIMENTS

DISCIPLINES = {
    'physics': {
        'name': 'Physics',
        'icon': '⚛️',
        'color': '#3b82f6',
        'description': 'Mechanics, Waves, Electricity, Optics & Modern Physics',
        'form_level': 'Form 1–4 / University',
        'experiments': PHYSICS_EXPERIMENTS,
    },
    'chemistry': {
        'name': 'Chemistry',
        'icon': '🧪',
        'color': '#10b981',
        'description': 'Volumetric Analysis, Electrochemistry, Thermochemistry & Kinetics',
        'form_level': 'Form 1–4 / University',
        'experiments': CHEMISTRY_EXPERIMENTS,
    },
    'biology': {
        'name': 'Biology',
        'icon': '🧬',
        'color': '#f59e0b',
        'description': 'Transport, Nutrition, Ecology, Genetics & Biochemistry',
        'form_level': 'Form 1–4 / University',
        'experiments': BIOLOGY_EXPERIMENTS,
    },
    'computer_science': {
        'name': 'Computer Science',
        'icon': '💻',
        'color': '#8b5cf6',
        'description': 'Algorithms, Data Structures, Digital Logic & Networks',
        'form_level': 'Form 3–4 / University',
        'experiments': COMPUTER_SCIENCE_EXPERIMENTS,
    },
    'electronics': {
        'name': 'Electronics',
        'icon': '⚡',
        'color': '#ef4444',
        'description': 'Semiconductors, RC Circuits, Op-Amps & Power Electronics',
        'form_level': 'Form 4 / University',
        'experiments': ELECTRONICS_EXPERIMENTS,
    },
}


def get_experiment_class(discipline: str, experiment_type: str):
    disc = DISCIPLINES.get(discipline)
    if not disc:
        return None
    return disc['experiments'].get(experiment_type)


def list_all_experiments():
    result = []
    for disc_key, disc_data in DISCIPLINES.items():
        for exp_key, exp_cls in disc_data['experiments'].items():
            result.append({
                'discipline': disc_key,
                'discipline_name': disc_data['name'],
                'experiment_type': exp_key,
                'name': exp_cls.name,
                'difficulty': exp_cls.difficulty,
                'form_level': exp_cls.form_level,
                'topic': exp_cls.topic,
            })
    return result
