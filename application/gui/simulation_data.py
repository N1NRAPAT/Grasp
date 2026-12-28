"""Deterministic synthetic clinostat telemetry; no hardware or network dependencies."""
from __future__ import annotations

import json
import math
import random
from pathlib import Path

FIXTURE = Path(__file__).parent / 'fixtures' / 'simulated_telemetry.json'
UNITS = {
    'elapsed_s': 's',
    'environment.relative_humidity_pct': '% RH',
    'environment.soil_water_content_pct': '% VWC',
    'environment.temperature_c': '°C',
    'environment.co2_ppm': 'ppm (molar fraction)',
    'mechanics.*.target_rpm': 'rev/min',
    'mechanics.*.speed_rpm': 'rev/min',
    'mechanics.*.angle_deg': 'deg',
    'mechanics.*.angular_velocity_rad_s': 'rad/s',
    'mechanics.*.radius_m': 'm',
    'mechanics.*.centripetal_acceleration_m_s2': 'm/s²',
}
AXES = {'outer_axis': (1.2, 0.10), 'inner_axis': (0.8, 0.06)}


def generate(count: int = 181, dt: float = 2.0, seed: int = 42) -> dict:
    if count < 2 or not math.isfinite(dt) or dt <= 0:
        raise ValueError('Need at least two samples and positive interval')
    rng = random.Random(seed)
    angles = dict.fromkeys(AXES, 0.0)
    prev_omega = {}
    records = []
    for i in range(count):
        t = i * dt
        # Oscillations plus modest measurement noise; NOT a biological model.
        temp = 23.5 + .25 * math.sin(t / 90) + rng.gauss(0, .025)
        rh = 67.0 + .85 * math.sin(t / 120 + 1) + rng.gauss(0, .10)
        vwc = 36.8 - .00015 * t + rng.gauss(0, .035)
        co2 = 485 + 12 * math.sin(t / 100) + rng.gauss(0, 1.5)
        environment = {
            'temperature_c': round(temp, 2),
            'relative_humidity_pct': round(rh, 2),
            'soil_water_content_pct': round(vwc, 2),
            'co2_ppm': round(co2, 1),
        }
        mechanics = {}
        for j, (axis, (target, radius)) in enumerate(AXES.items()):
            speed = round(target + 0.018 * math.sin(t / 18 + j) + rng.gauss(0, .004), 4)
            omega = speed * 2 * math.pi / 60
            if i:
                # Trapezoidal integration of measured angular speed.
                angles[axis] = (angles[axis] + math.degrees((prev_omega[axis] + omega) / 2 * dt)) % 360
            prev_omega[axis] = omega
            mechanics[axis] = {
                'target_rpm': target,
                'speed_rpm': speed,
                'angle_deg': round(angles[axis], 4) % 360,
                'angular_velocity_rad_s': round(omega, 7),
                'radius_m': radius,
                'centripetal_acceleration_m_s2': round(radius * omega ** 2, 9),
            }
        records.append({'sequence': i, 'elapsed_s': round(t, 6),
                        'environment': environment, 'mechanics': mechanics})
    return {
        'schema_version': 1,
        'synthetic': True,
        'sample_interval_s': dt,
        'units': UNITS,
        'assumptions': {
            'soil_water_content': 'Volumetric water content (VWC); no ADC calibration assumed.',
            'axis_radii': 'Illustrative radii; these are not measured CAD dimensions.',
            'acceleration': 'Single-axis r*omega^2 estimate at illustrative radius; not combined acceleration or effective gravity.',
            'time': 'Elapsed simulation seconds, not observed timestamps.',
            'purpose': 'GUI and data-contract testing only; not agronomic target values or measured data.',
        },
        'samples': records,
    }


def load(path: Path = FIXTURE) -> dict:
    dataset = json.loads(path.read_text(encoding='utf-8'))
    if dataset.get('schema_version') != 1 or dataset.get('synthetic') is not True:
        raise ValueError('Expected schema v1 synthetic telemetry')
    records = dataset['samples']
    dt = dataset['sample_interval_s']
    if len(records) < 2 or not isinstance(dt, (int, float)) or not math.isfinite(dt) or dt <= 0:
        raise ValueError('Invalid sample count or interval')
    def number(value):
        if type(value) not in (int, float) or not math.isfinite(value):
            raise ValueError('Expected finite numeric measurement')
        return value
    for i, row in enumerate(records):
        if row['sequence'] != i or not math.isclose(number(row['elapsed_s']), i * dt, abs_tol=1e-6):
            raise ValueError('Unexpected sequence or elapsed time')
        env = row['environment']
        if not 0 <= number(env['relative_humidity_pct']) <= 100 or not 0 <= number(env['soil_water_content_pct']) <= 100:
            raise ValueError('Invalid percentage')
        if number(env['temperature_c']) < -273.15 or not 0 <= number(env['co2_ppm']) <= 1e6:
            raise ValueError('Invalid temperature or CO2')
        for a in AXES:
            m = row['mechanics'][a]
            speed = number(m['speed_rpm'])
            omega = number(m['angular_velocity_rad_s'])
            radius = number(m['radius_m'])
            acceleration = number(m['centripetal_acceleration_m_s2'])
            if number(m['target_rpm']) < 0 or speed < 0 or radius <= 0 or not 0 <= number(m['angle_deg']) < 360:
                raise ValueError('Invalid axis measurement')
            if not math.isclose(omega, speed * 2 * math.pi / 60, abs_tol=5.1e-8):
                raise ValueError('Angular velocity inconsistent with motor speed')
            if not math.isclose(acceleration, radius * omega**2, abs_tol=5e-9):
                raise ValueError('Centripetal acceleration inconsistent with radius and speed')
    return dataset


if __name__ == '__main__':
    FIXTURE.parent.mkdir(parents=True, exist_ok=True)
    FIXTURE.write_text(json.dumps(generate(), indent=2, ensure_ascii=False, allow_nan=False) + '\n', encoding='utf-8')
    print(f'Wrote {len(load()["samples"])} samples to {FIXTURE}')
