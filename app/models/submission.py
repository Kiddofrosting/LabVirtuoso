"""Submission Model"""
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from app.extensions import mongo
from bson.objectid import ObjectId


class Submission:
    def __init__(self, data: Dict[str, Any]):
        self.id = str(data.get('_id', ''))
        self.experiment_id = data.get('experiment_id', '')
        self.user_id = data.get('user_id', '')
        self.discipline = data.get('discipline', '')
        self.experiment_type = data.get('experiment_type', '')
        self.parameters = data.get('parameters', {})
        self.submission_data = data.get('submission_data', {})
        self.simulation_results = data.get('simulation_results', {})
        self.score = data.get('score', 0.0)
        self.max_score = data.get('max_score', 100.0)
        self.feedback = data.get('feedback', [])
        self.evaluation = data.get('evaluation', {})
        self.submitted_at = data.get('submitted_at', datetime.now(timezone.utc))
        self.time_spent = data.get('time_spent', 0)  # seconds

    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'experiment_id': self.experiment_id,
            'user_id': self.user_id,
            'discipline': self.discipline,
            'experiment_type': self.experiment_type,
            'parameters': self.parameters,
            'submission_data': self.submission_data,
            'simulation_results': self.simulation_results,
            'score': self.score,
            'max_score': self.max_score,
            'percentage': round((self.score / self.max_score * 100) if self.max_score > 0 else 0, 1),
            'feedback': self.feedback,
            'evaluation': self.evaluation,
            'submitted_at': self.submitted_at.isoformat() if hasattr(self.submitted_at, 'isoformat') else str(self.submitted_at),
            'time_spent': self.time_spent,
            'grade': self._get_grade(),
        }

    def _get_grade(self) -> str:
        pct = (self.score / self.max_score * 100) if self.max_score > 0 else 0
        if pct >= 80: return 'A'
        if pct >= 70: return 'B'
        if pct >= 60: return 'C'
        if pct >= 50: return 'D'
        return 'E'

    @staticmethod
    def create(experiment_id, user_id, discipline, experiment_type,
               parameters, submission_data, simulation_results=None,
               time_spent=0) -> 'Submission':
        doc = {
            'experiment_id': experiment_id,
            'user_id': user_id,
            'discipline': discipline,
            'experiment_type': experiment_type,
            'parameters': parameters,
            'submission_data': submission_data,
            'simulation_results': simulation_results or {},
            'score': 0.0,
            'max_score': 100.0,
            'feedback': [],
            'evaluation': {},
            'submitted_at': datetime.now(timezone.utc),
            'time_spent': time_spent,
        }
        result = mongo.db.submissions.insert_one(doc)
        doc['_id'] = result.inserted_id
        return Submission(doc)

    def update_evaluation(self, evaluation: dict, score: float, feedback: list):
        mongo.db.submissions.update_one(
            {'_id': ObjectId(self.id)},
            {'$set': {'evaluation': evaluation, 'score': score, 'feedback': feedback}}
        )
        self.evaluation = evaluation
        self.score = score
        self.feedback = feedback

    @staticmethod
    def get_by_user(user_id: str, limit=50):
        docs = mongo.db.submissions.find(
            {'user_id': user_id}
        ).sort('submitted_at', -1).limit(limit)
        return [Submission(d) for d in docs]

    @staticmethod
    def get_by_experiment(experiment_id: str):
        docs = mongo.db.submissions.find({'experiment_id': experiment_id})
        return [Submission(d) for d in docs]
