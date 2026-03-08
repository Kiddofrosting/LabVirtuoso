"""Simulation Service — runs experiments and evaluates submissions"""
from app.disciplines import get_experiment_class, DISCIPLINES
from app.models.submission import Submission
from app.models.user import User


class SimulationService:

    @staticmethod
    def run_experiment(discipline: str, experiment_type: str, params: dict) -> dict:
        cls = get_experiment_class(discipline, experiment_type)
        if not cls:
            return {'success': False, 'error': f'Experiment {experiment_type} not found in {discipline}'}
        try:
            return cls.run(params)
        except Exception as e:
            return {'success': False, 'error': str(e)}

    @staticmethod
    def submit_and_evaluate(discipline: str, experiment_type: str, params: dict,
                            submission_data: dict, sim_results: dict,
                            user_id: str, time_spent: int = 0) -> dict:
        cls = get_experiment_class(discipline, experiment_type)
        if not cls:
            return {'success': False, 'error': 'Experiment not found'}
        try:
            evaluation = cls.evaluate(submission_data, sim_results)
            sub = Submission.create(
                experiment_id=f'{discipline}_{experiment_type}',
                user_id=user_id,
                discipline=discipline,
                experiment_type=experiment_type,
                parameters=params,
                submission_data=submission_data,
                simulation_results=sim_results,
                time_spent=time_spent,
            )
            sub.update_evaluation(
                evaluation=evaluation,
                score=evaluation.get('score', 0),
                feedback=evaluation.get('feedback', []),
            )
            # Update user stats
            user = User.get_by_id(user_id)
            if user:
                user.update_stats(evaluation.get('score', 0))
            return {'success': True, 'submission': sub.to_dict(), 'evaluation': evaluation}
        except Exception as e:
            return {'success': False, 'error': str(e)}

    @staticmethod
    def get_experiment_info(discipline: str, experiment_type: str) -> dict:
        cls = get_experiment_class(discipline, experiment_type)
        if not cls:
            return None
        return {
            'name': cls.name,
            'discipline': discipline,
            'experiment_type': experiment_type,
            'difficulty': cls.difficulty,
            'form_level': cls.form_level,
            'topic': cls.topic,
            'learning_objectives': cls.learning_objectives,
            'parameters': cls.get_parameters(),
        }

    @staticmethod
    def get_user_history(user_id: str):
        submissions = Submission.get_by_user(user_id, limit=50)
        return [s.to_dict() for s in submissions]

    @staticmethod
    def get_leaderboard(discipline: str = None, limit: int = 10):
        from app.extensions import mongo
        match = {'discipline': discipline} if discipline else {}
        pipeline = [
            {'$match': match},
            {'$group': {
                '_id': '$user_id',
                'total_score': {'$sum': '$score'},
                'count': {'$sum': 1},
                'avg_score': {'$avg': '$score'},
            }},
            {'$sort': {'total_score': -1}},
            {'$limit': limit},
        ]
        results = list(mongo.db.submissions.aggregate(pipeline))
        leaderboard = []
        for i, r in enumerate(results, 1):
            user = User.get_by_id(r['_id'])
            leaderboard.append({
                'rank': i,
                'username': user.username if user else 'Unknown',
                'full_name': user.full_name if user else 'Unknown',
                'total_score': round(r['total_score'], 1),
                'avg_score': round(r['avg_score'], 1),
                'experiments': r['count'],
            })
        return leaderboard
