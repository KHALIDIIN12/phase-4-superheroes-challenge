

from flask import Flask, request, make_response, jsonify
from flask_migrate import Migrate
from flask_restful import Api, Resource
from sqlalchemy.exc import IntegrityError
from models import db, Hero, Power, HeroPower
import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE = os.environ.get(
    "DB_URI", f"sqlite:///{os.path.join(BASE_DIR, 'app.db')}")

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.json.compact = False

migrate = Migrate(app, db)
db.init_app(app)


api = Api(app)

@app.route('/')
def index():
    return '<h1>Code challenge</h1>'


@app.route('/heroes', methods=['GET'])
def get_heroes():
    heroes = Hero.query.all()
    hero_dicts = [hero.to_dict(only=('id', 'name', 'super_name')) for hero in heroes]
    return make_response(jsonify(hero_dicts), 200)


@app.route('/heroes/<int:id>', methods=['GET'])
def get_hero_by_id(id):
    hero = Hero.query.filter_by(id=id).first()
    if hero:
        
        return make_response(jsonify(hero.to_dict()), 200)
    return make_response(jsonify({"error": "Hero not found"}), 404)


@app.route('/powers', methods=['GET'])
def get_powers():
    powers = Power.query.all()
    power_dicts = [power.to_dict(only=('id', 'name', 'description')) for power in powers]
    return make_response(jsonify(power_dicts), 200)


@app.route('/powers/<int:id>', methods=['GET', 'PATCH'])
def power_by_id(id):
    power = Power.query.filter_by(id=id).first()
    if not power:
        return make_response(jsonify({"error": "Power not found"}), 404)

    if request.method == 'GET':
        return make_response(jsonify(power.to_dict(only=('id', 'name', 'description'))), 200)

    elif request.method == 'PATCH':
        data = request.get_json()
        try:
           
            if "description" in data:
                power.description = data["description"]
                db.session.commit()
                return make_response(jsonify(power.to_dict(only=('id', 'name', 'description'))), 200)
        except ValueError:
            
            return make_response(jsonify({"errors": ["validation errors"]}), 400)


@app.route('/hero_powers', methods=['POST'])
def create_hero_power():
    data = request.get_json()
    try:
        new_hero_power = HeroPower(
            strength=data.get('strength'),
            hero_id=data.get('hero_id'),
            power_id=data.get('power_id')
        )
        db.session.add(new_hero_power)
        db.session.commit()
        
       
        return make_response(jsonify(new_hero_power.to_dict()), 200)

    except (ValueError, IntegrityError):
        db.session.rollback()
       
        return make_response(jsonify({"errors": ["validation errors"]}), 400)

if __name__ == '__main__':
    app.run(port=5555, debug=True)