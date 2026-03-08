"""
LabVirtuoso — Database Initialisation Script
Run this once: python scripts/init_db.py

Creates:
  - MongoDB indexes for performance
  - Admin account (admin@labvirtuoso.ke / Admin1234!)
  - Demo instructor account (teacher@labvirtuoso.ke / Teacher1234!)
"""

import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from dotenv import load_dotenv
load_dotenv()

# BUG FIX: create_app() now accepts APP_ENV / FLASK_ENV or falls back to 'default'.
# Previously passing os.environ.get('FLASK_ENV') could cause a KeyError if the
# variable was set to an unrecognised value (e.g. 'False', 'true', or unset).
from app import create_app
from app.extensions import mongo
from app.models.user import User
from pymongo import ASCENDING, DESCENDING
from pymongo.errors import OperationFailure
from bson import ObjectId


def _safe_create_index(collection, keys, **kwargs):
    """Create an index, dropping any conflicting same-key index with a different name first.

    MongoDB raises OperationFailure (code 85 IndexOptionsConflict) when you try
    to create an index on a key spec that already exists but was given a
    different name on a previous run.  We detect that, drop the old index by
    its key spec, then recreate with the correct name.
    """
    try:
        collection.create_index(keys, **kwargs)
    except OperationFailure as e:
        if e.code == 85:  # IndexOptionsConflict — same keys, different name
            # Find and drop the conflicting index by its key spec
            key_doc = {k: v for k, v in keys}
            existing_indexes = collection.index_information()
            for idx_name, idx_info in existing_indexes.items():
                if idx_name == '_id_':
                    continue
                existing_key_doc = {k: v for k, v in idx_info['key']}
                if existing_key_doc == key_doc:
                    print(f"    ↻ Dropping conflicting index '{idx_name}' on {collection.name} to recreate as '{kwargs.get('name', '?')}'")
                    collection.drop_index(idx_name)
                    break
            # Retry after dropping the conflicting index
            collection.create_index(keys, **kwargs)
        elif e.code == 86:  # IndexKeySpecsConflict — identical name, different keys
            print(f"    ⚠ Skipping index '{kwargs.get('name')}' on {collection.name}: already exists with same name.")
        else:
            raise


def init_indexes(db):
    print("Creating MongoDB indexes…")

    # Users
    _safe_create_index(db.users, [('email', ASCENDING)],    unique=True, name='idx_users_email')
    _safe_create_index(db.users, [('username', ASCENDING)], unique=True, name='idx_users_username')
    _safe_create_index(db.users, [('role', ASCENDING)],               name='idx_users_role')
    _safe_create_index(db.users, [('total_score', DESCENDING)],       name='idx_users_score')

    # Submissions
    _safe_create_index(db.submissions, [('user_id', ASCENDING)],                               name='idx_sub_user')
    _safe_create_index(db.submissions, [('experiment_id', ASCENDING)],                         name='idx_sub_exp')
    _safe_create_index(db.submissions, [('discipline', ASCENDING)],                            name='idx_sub_disc')
    _safe_create_index(db.submissions, [('user_id', ASCENDING), ('submitted_at', DESCENDING)], name='idx_sub_user_date')
    _safe_create_index(db.submissions, [('discipline', ASCENDING), ('score', DESCENDING)],     name='idx_sub_disc_score')
    _safe_create_index(db.submissions, [('submitted_at', DESCENDING)],                         name='idx_sub_date')

    # TTL for simulation sessions (expire after 24 h)
    _safe_create_index(
        db.simulation_sessions,
        [('created_at', ASCENDING)],
        expireAfterSeconds=86400,
        name='idx_sessions_ttl'
    )
    print("  ✅ Indexes created.")


def create_seed_users():
    print("Creating seed accounts…")

    # Admin
    existing = User.get_by_email('admin@labvirtuoso.ke')
    if not existing:
        user = User.create_user(
            email='admin@labvirtuoso.ke',
            username='admin',
            password='Admin1234!',
            first_name='Lab',
            last_name='Admin',
            school='LabVirtuoso HQ',
            grade_level='Administrator',
        )
        if user:
            mongo.db.users.update_one({'_id': ObjectId(user.id)}, {'$set': {'role': 'admin'}})
            print("  ✅ Admin: admin@labvirtuoso.ke / Admin1234!")
        else:
            print("  ⚠️  Admin already exists.")
    else:
        print("  ⚠️  Admin already exists.")

    # Demo instructor
    existing2 = User.get_by_email('teacher@labvirtuoso.ke')
    if not existing2:
        teacher = User.create_user(
            email='teacher@labvirtuoso.ke',
            username='mwalimu_demo',
            password='Teacher1234!',
            first_name='Demo',
            last_name='Teacher',
            school='Demo Secondary School',
            grade_level='Teacher / Instructor',
        )
        if teacher:
            mongo.db.users.update_one({'_id': ObjectId(teacher.id)}, {'$set': {'role': 'instructor'}})
            print("  ✅ Instructor: teacher@labvirtuoso.ke / Teacher1234!")
    else:
        print("  ⚠️  Demo accounts already exist.")


def main():
    print("=" * 55)
    print("  LabVirtuoso — Database Initialisation")
    print("=" * 55)
    app = create_app('development')
    with app.app_context():
        db = mongo.db
        init_indexes(db)
        create_seed_users()
    print("=" * 55)
    print("  ✅ Database initialisation complete!")
    print("  🚀 Run: python run.py")
    print("=" * 55)


if __name__ == '__main__':
    main()
