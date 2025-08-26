from flask_sqlalchemy import SQLAlchemy
from datetime import datetime


db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    favorites = db.relationship('Favorite', back_populates='user', cascade='all, delete-orphan')

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'created_at': self.created_at.isoformat()
        }


class Planet(db.Model):
    __tablename__ = 'planets'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    climate = db.Column(db.String(120))
    terrain = db.Column(db.String(120))

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'climate': self.climate,
            'terrain': self.terrain
        }


class People(db.Model):
    __tablename__ = 'people'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    birth_year = db.Column(db.String(20))
    gender = db.Column(db.String(40))

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'birth_year': self.birth_year,
            'gender': self.gender
        }


class Favorite(db.Model):
    __tablename__ = 'favorites'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    planet_id = db.Column(db.Integer, db.ForeignKey('planets.id'), nullable=True)
    people_id = db.Column(db.Integer, db.ForeignKey('people.id'), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', back_populates='favorites')
    planet = db.relationship('Planet')
    people = db.relationship('People')

    __table_args__ = (
        db.CheckConstraint('(planet_id IS NOT NULL) OR (people_id IS NOT NULL)', name='fav_must_have_one'),
        db.UniqueConstraint('user_id', 'planet_id', name='uq_user_planet_fav'),
        db.UniqueConstraint('user_id', 'people_id', name='uq_user_people_fav')
    )

    def to_dict(self):
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'created_at': self.created_at.isoformat()
        }
        if self.planet_id:
            data['type'] = 'planet'
            data['planet'] = self.planet.to_dict() if self.planet else {'id': self.planet_id}
        if self.people_id:
            data['type'] = 'people'
            data['people'] = self.people.to_dict() if self.people else {'id': self.people_id}
        return data