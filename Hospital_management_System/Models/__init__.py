from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Export `db` for `from Models import db` imports
__all__ = ["db"]
