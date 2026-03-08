"""Experiments Routes"""
from flask import Blueprint, redirect, url_for
from flask_login import login_required
experiments_bp = Blueprint('experiments', __name__)
