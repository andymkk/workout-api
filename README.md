# Workout Tracker API

## Description
A Flask REST API for personal trainers to track workouts and the exercises in them.
Exercises are reusable across workouts; each workout/exercise link stores sets, reps
and/or duration. Built with Flask, Flask-SQLAlchemy, Flask-Migrate and Marshmallow.

## Installation
```bash
git clone <your-repo-url>
cd workout-api
pipenv install
pipenv shell
cd server
export FLASK_APP=app.py
flask db init
flask db migrate -m "create exercises, workouts, workout_exercises"
flask db upgrade head
python seed.py
```

## Run
```bash
flask run -p 5555
# or: python app.py
```
API runs at http://localhost:5555

## Validations
- **Table constraints:** non-blank exercise name/category, unique exercise name, workout
  duration > 0, reps/sets/duration_seconds > 0, reps or duration required, unique
  (workout, exercise) pair.
- **Model validations:** non-blank text, boolean `equipment_needed`, valid `date`,
  positive integers for duration/reps/sets.
- **Schema validations:** required fields, length and range limits, non-blank name,
  reps-or-duration rule.

## Endpoints
| Method | Path | Description |
|---|---|---|
| GET | `/workouts` | List all workouts |
| GET | `/workouts/<id>` | One workout with its exercises, including reps/sets/duration |
| POST | `/workouts` | Create a workout (`date`, `duration_minutes`, `notes`) |
| DELETE | `/workouts/<id>` | Delete a workout and its workout_exercises |
| GET | `/exercises` | List all exercises |
| GET | `/exercises/<id>` | One exercise with the workouts it appears in |
| POST | `/exercises` | Create an exercise (`name`, `category`, `equipment_needed`) |
| DELETE | `/exercises/<id>` | Delete an exercise and its workout_exercises |
| POST | `/workouts/<workout_id>/exercises/<exercise_id>/workout_exercises` | Add an exercise to a workout (`reps`, `sets`, `duration_seconds`) |

Errors: 400 schema validation, 404 not found, 409 database constraint, 422 model validation.

### Example
```bash
curl -X POST localhost:5555/workouts -H "Content-Type: application/json" \
  -d '{"date":"2026-12-10","duration_minutes":50,"notes":"Upper body"}'
curl -X POST localhost:5555/workouts/1/exercises/2/workout_exercises \
  -H "Content-Type: application/json" -d '{"sets":3,"reps":12}'
```
