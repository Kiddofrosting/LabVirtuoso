"""Main Routes"""
from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app.disciplines import DISCIPLINES, list_all_experiments
from app.services.simulation_service import SimulationService

main_bp = Blueprint('main', __name__)


@main_bp.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('index.html', disciplines=DISCIPLINES)


@main_bp.route('/dashboard')
@login_required
def dashboard():
    history = SimulationService.get_user_history(current_user.id)
    leaderboard = SimulationService.get_leaderboard(limit=5)
    all_experiments = list_all_experiments()
    return render_template('dashboard.html',
                           disciplines=DISCIPLINES,
                           history=history[:5],
                           leaderboard=leaderboard,
                           all_experiments=all_experiments,
                           total_experiments=len(all_experiments))


@main_bp.route('/disciplines')
@login_required
def disciplines():
    all_exps = list_all_experiments()
    return render_template('disciplines/list.html', disciplines=DISCIPLINES, all_experiments=all_exps)


@main_bp.route('/disciplines/<discipline_key>')
@login_required
def discipline_detail(discipline_key):
    disc = DISCIPLINES.get(discipline_key)
    if not disc:
        return redirect(url_for('main.disciplines'))
    experiments_info = []
    for exp_key, exp_cls in disc['experiments'].items():
        experiments_info.append({
            'key': exp_key,
            'name': exp_cls.name,
            'difficulty': exp_cls.difficulty,
            'form_level': exp_cls.form_level,
            'topic': exp_cls.topic,
            'learning_objectives': exp_cls.learning_objectives,
        })
    return render_template('disciplines/detail.html',
                           discipline=disc,
                           discipline_key=discipline_key,
                           experiments=experiments_info)


@main_bp.route('/leaderboard')
@login_required
def leaderboard():
    overall = SimulationService.get_leaderboard(limit=20)
    per_discipline = {}
    for disc_key in DISCIPLINES.keys():
        per_discipline[disc_key] = SimulationService.get_leaderboard(discipline=disc_key, limit=10)
    return render_template('leaderboard.html', overall=overall, per_discipline=per_discipline,
                           disciplines=DISCIPLINES)
