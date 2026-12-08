from flask import Flask, jsonify, make_response, request
from flask_migrate import Migrate
from marshmallow import ValidationError
from sqlalchemy.exc import IntegrityError

from models import db, Exercise, Workout, WorkoutExercise
from schemas import (
    ExerciseSchema, ExerciseDetailSchema,
    WorkoutSchema, WorkoutDetailSchema,
    WorkoutExerciseSchema,
)

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.json.compact = False

migrate = Migrate(app, db)
db.init_app(app)

exercise_schema = ExerciseSchema()
exercises_schema = ExerciseSchema(many=True)
exercise_detail_schema = ExerciseDetailSchema()
workout_schema = WorkoutSchema()
workouts_schema = WorkoutSchema(many=True)
workout_detail_schema = WorkoutDetailSchema()
workout_exercise_schema = WorkoutExerciseSchema()


def error(message, status):
    return make_response(jsonify({"error": message}), status)


def save(obj):
    """Add and commit; returns an error response on failure, else None."""
    try:
        db.session.add(obj)
        db.session.commit()
    except IntegrityError as e:
        db.session.rollback()
        return error(f"Database constraint violated: {e.orig}", 409)
    return None


def build(model, **kwargs):
    """Instantiate a model, converting model-level ValueErrors to a 422 response."""
    try:
        return model(**kwargs), None
    except ValueError as e:
        return None, error(str(e), 422)


@app.errorhandler(ValidationError)
def handle_validation_error(e):
    return make_response(jsonify({"errors": e.messages}), 400)


@app.errorhandler(404)
def handle_404(e):
    return error("Resource not found.", 404)


@app.errorhandler(400)
def handle_bad_request(e):
    return error("Request body must be valid JSON.", 400)


# ---------- Workouts ----------
@app.route("/workouts", methods=["GET"])
def get_workouts():
    return make_response(jsonify(workouts_schema.dump(Workout.query.all())), 200)


@app.route("/workouts/<int:id>", methods=["GET"])
def get_workout(id):
    workout = db.get_or_404(Workout, id)
    return make_response(jsonify(workout_detail_schema.dump(workout)), 200)


@app.route("/workouts", methods=["POST"])
def create_workout():
    data = workout_schema.load(request.get_json(force=True))
    workout, err = build(Workout, **data)
    if err:
        return err
    err = save(workout)
    if err:
        return err
    return make_response(jsonify(workout_schema.dump(workout)), 201)


@app.route("/workouts/<int:id>", methods=["DELETE"])
def delete_workout(id):
    workout = db.get_or_404(Workout, id)
    db.session.delete(workout)  # cascades to WorkoutExercises
    db.session.commit()
    return make_response("", 204)


# ---------- Exercises ----------
@app.route("/exercises", methods=["GET"])
def get_exercises():
    return make_response(jsonify(exercises_schema.dump(Exercise.query.all())), 200)


@app.route("/exercises/<int:id>", methods=["GET"])
def get_exercise(id):
    exercise = db.get_or_404(Exercise, id)
    return make_response(jsonify(exercise_detail_schema.dump(exercise)), 200)


@app.route("/exercises", methods=["POST"])
def create_exercise():
    data = exercise_schema.load(request.get_json(force=True))
    exercise, err = build(Exercise, **data)
    if err:
        return err
    err = save(exercise)
    if err:
        return err
    return make_response(jsonify(exercise_schema.dump(exercise)), 201)


@app.route("/exercises/<int:id>", methods=["DELETE"])
def delete_exercise(id):
    exercise = db.get_or_404(Exercise, id)
    db.session.delete(exercise)  # cascades to WorkoutExercises
    db.session.commit()
    return make_response("", 204)


# ---------- Add exercise to workout ----------
@app.route(
    "/workouts/<int:workout_id>/exercises/<int:exercise_id>/workout_exercises",
    methods=["POST"],
)
def add_exercise_to_workout(workout_id, exercise_id):
    workout = db.get_or_404(Workout, workout_id)
    exercise = db.get_or_404(Exercise, exercise_id)
    data = workout_exercise_schema.load(request.get_json(force=True))
    we, err = build(WorkoutExercise, workout=workout, exercise=exercise, **data)
    if err:
        return err
    err = save(we)
    if err:
        return err
    return make_response(jsonify(workout_exercise_schema.dump(we)), 201)


if __name__ == "__main__":
    app.run(port=5555, debug=True)
