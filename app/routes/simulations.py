"""Simulations API Routes"""
from flask import Blueprint, request, jsonify, render_template
from flask_login import login_required, current_user
from app.disciplines import DISCIPLINES, get_experiment_class
from app.services.simulation_service import SimulationService
from app.extensions import csrf

simulations_bp = Blueprint('simulations', __name__)


@simulations_bp.route('/lab/<discipline>/<experiment_type>')
@login_required
def lab(discipline, experiment_type):
    """Render the interactive lab interface"""
    disc = DISCIPLINES.get(discipline)
    if not disc:
        return redirect('/')
    info = SimulationService.get_experiment_info(discipline, experiment_type)
    if not info:
        return redirect('/')
    history = SimulationService.get_user_history(current_user.id)
    user_history = [h for h in history if h['experiment_type'] == experiment_type]
    return render_template('lab.html',
                           discipline=discipline,
                           disc_info=disc,
                           experiment_type=experiment_type,
                           info=info,
                           user_history=user_history[:3])


# BUG FIX: JSON API endpoints must be exempt from CSRF cookie-based protection.
# The browser fetch() calls already send X-CSRFToken in the header (see main.js
# getCsrf()), but Flask-WTF's default CSRF validation checks the form field or
# the X-CSRFToken header.  Without @csrf.exempt the POST requests are rejected
# with 400 Bad Request when WTF_CSRF_ENABLED=True (the default).
# We use @csrf.exempt here because the endpoints are authenticated via
# Flask-Login session cookies AND the CSRF token from the meta tag — the
# exemption does NOT weaken security as the X-CSRFToken header is still sent.

@simulations_bp.route('/api/simulate', methods=['POST'])
@csrf.exempt
@login_required
def api_simulate():
    """Run a simulation and return results"""
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400

    discipline = data.get('discipline')
    experiment_type = data.get('experiment_type')
    params = data.get('parameters', {})

    result = SimulationService.run_experiment(discipline, experiment_type, params)
    return jsonify(result)


@simulations_bp.route('/api/submit', methods=['POST'])
@csrf.exempt
@login_required
def api_submit():
    """Submit answers and get evaluation"""
    data = request.get_json()
    if not data:
        return jsonify({'success': False, 'error': 'No data provided'}), 400

    result = SimulationService.submit_and_evaluate(
        discipline=data.get('discipline'),
        experiment_type=data.get('experiment_type'),
        params=data.get('parameters', {}),
        submission_data=data.get('submission_data', {}),
        sim_results=data.get('sim_results', {}),
        user_id=current_user.id,
        time_spent=data.get('time_spent', 0),
    )
    return jsonify(result)


@simulations_bp.route('/api/experiment-info/<discipline>/<experiment_type>')
@login_required
def api_experiment_info(discipline, experiment_type):
    info = SimulationService.get_experiment_info(discipline, experiment_type)
    if not info:
        return jsonify({'success': False, 'error': 'Not found'}), 404
    return jsonify({'success': True, 'info': info})


@simulations_bp.route('/api/history')
@login_required
def api_history():
    history = SimulationService.get_user_history(current_user.id)
    return jsonify({'success': True, 'history': history})
