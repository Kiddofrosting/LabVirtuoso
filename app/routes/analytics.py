"""Analytics Routes"""
from flask import Blueprint, jsonify, render_template
from flask_login import login_required, current_user
from app.services.simulation_service import SimulationService
from app.disciplines import DISCIPLINES
from app.extensions import csrf

analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/analytics')
@login_required
def analytics():
    history = SimulationService.get_user_history(current_user.id)
    leaderboard = SimulationService.get_leaderboard(limit=10)
    return render_template('analytics.html', history=history, leaderboard=leaderboard,
                           disciplines=DISCIPLINES, user=current_user)


# BUG FIX: JSON API endpoint needs CSRF exemption (same reason as simulations.py).
@analytics_bp.route('/api/analytics/user')
@csrf.exempt
@login_required
def api_user_analytics():
    history = SimulationService.get_user_history(current_user.id)
    # Aggregate by discipline
    by_discipline = {}
    for h in history:
        d = h.get('discipline', 'unknown')
        if d not in by_discipline:
            by_discipline[d] = {'count': 0, 'total_score': 0, 'avg': 0}
        by_discipline[d]['count'] += 1
        by_discipline[d]['total_score'] += h.get('score', 0)
    for d in by_discipline:
        c = by_discipline[d]['count']
        by_discipline[d]['avg'] = round(by_discipline[d]['total_score'] / c, 1) if c else 0
    return jsonify({'success': True, 'history': history, 'by_discipline': by_discipline,
                    'total': len(history)})
