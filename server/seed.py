#!/usr/bin/env python3
from datetime import date

from app import app
from models import db, Exercise, Workout, WorkoutExercise

with app.app_context():
    # Reset data (children first)
    WorkoutExercise.query.delete()
    Workout.query.delete()
    Exercise.query.delete()

    squat = Exercise(name="Squat", category="Strength", equipment_needed=True)
    pushup = Exercise(name="Push-up", category="Strength", equipment_needed=False)
    plank = Exercise(name="Plank", category="Core", equipment_needed=False)
    run = Exercise(name="Treadmill Run", category="Cardio", equipment_needed=True)
    db.session.add_all([squat, pushup, plank, run])

    leg_day = Workout(date=date(2026, 12, 1), duration_minutes=60, notes="Focus on form.")
    full_body = Workout(date=date(2026, 12, 3), duration_minutes=45, notes="Light session.")
    cardio = Workout(date=date(2026, 12, 5), duration_minutes=30, notes=None)
    db.session.add_all([leg_day, full_body, cardio])

    db.session.add_all([
        WorkoutExercise(workout=leg_day, exercise=squat, sets=4, reps=8),
        WorkoutExercise(workout=leg_day, exercise=plank, sets=3, duration_seconds=60),
        WorkoutExercise(workout=full_body, exercise=pushup, sets=3, reps=15),
        WorkoutExercise(workout=full_body, exercise=plank, sets=2, duration_seconds=45),
        WorkoutExercise(workout=cardio, exercise=run, sets=1, duration_seconds=1200),
    ])

    db.session.commit()
    print("Seeded exercises, workouts and workout_exercises.")
