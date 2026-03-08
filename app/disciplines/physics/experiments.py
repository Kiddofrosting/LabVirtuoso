"""
Physics Experiments — Kenya KNEC/CBC Curriculum
Form 1-4 & University Level

Experiments:
1. Projectile Motion (Form 3 - Mechanics)
2. Simple Pendulum & SHM (Form 3 - Waves)
3. Ohm's Law & Electrical Circuits (Form 2 - Electricity)
4. Snell's Law & Refraction (Form 3 - Optics)
5. Photoelectric Effect (Form 4 / University - Modern Physics)
"""

import math
from typing import Dict, Any, List, Optional, Tuple


class ProjectileMotionExperiment:
    name = "Projectile Motion"
    discipline = "physics"
    experiment_type = "projectile_motion"
    difficulty = "intermediate"
    form_level = "Form 3"
    topic = "Mechanics"
    learning_objectives = [
        "Resolve initial velocity into horizontal and vertical components",
        "Apply equations of motion to projectile problems",
        "Determine range, maximum height, and time of flight",
        "Understand the independence of horizontal and vertical motion",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'initial_velocity', 'label': 'Initial Velocity (m/s)', 'type': 'range',
             'min': 5, 'max': 100, 'default': 30, 'step': 1, 'unit': 'm/s'},
            {'name': 'launch_angle', 'label': 'Launch Angle (°)', 'type': 'range',
             'min': 1, 'max': 89, 'default': 45, 'step': 1, 'unit': '°'},
            {'name': 'initial_height', 'label': 'Launch Height (m)', 'type': 'range',
             'min': 0, 'max': 50, 'default': 0, 'step': 0.5, 'unit': 'm'},
            {'name': 'gravity', 'label': 'Gravitational Acceleration (m/s²)', 'type': 'select',
             'options': [
                 {'value': 9.81, 'label': 'Earth (9.81 m/s²)'},
                 {'value': 1.62, 'label': 'Moon (1.62 m/s²)'},
                 {'value': 3.72, 'label': 'Mars (3.72 m/s²)'},
             ], 'default': 9.81},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        v0 = float(params.get('initial_velocity', 30))
        angle = float(params.get('launch_angle', 45))
        h0 = float(params.get('initial_height', 0))
        g = float(params.get('gravity', 9.81))

        rad = math.radians(angle)
        v0x = v0 * math.cos(rad)
        v0y = v0 * math.sin(rad)

        # Time of flight
        discriminant = v0y**2 + 2 * g * h0
        t_flight = (v0y + math.sqrt(discriminant)) / g

        # Key measurements
        range_val = v0x * t_flight
        max_height = h0 + (v0y**2) / (2 * g)
        t_max_h = v0y / g
        impact_speed = math.sqrt(v0x**2 + (v0y - g*t_flight)**2)

        # Trajectory (100 points)
        trajectory = []
        n = 120
        for i in range(n + 1):
            t = (t_flight / n) * i
            x = round(v0x * t, 3)
            y = round(h0 + v0y * t - 0.5 * g * t**2, 3)
            vx = round(v0x, 3)
            vy = round(v0y - g * t, 3)
            if y >= -0.01:
                trajectory.append({'t': round(t, 3), 'x': x, 'y': max(0, y), 'vx': vx, 'vy': vy})

        return {
            'success': True,
            'measurements': {
                'time_of_flight': round(t_flight, 3),
                'range': round(range_val, 3),
                'max_height': round(max_height, 3),
                'time_to_max_height': round(t_max_h, 3),
                'v0x': round(v0x, 3),
                'v0y': round(v0y, 3),
                'impact_speed': round(impact_speed, 3),
            },
            'trajectory': trajectory,
            'equations': {
                'horizontal': f'x = {round(v0x,2)}t',
                'vertical': f'y = {h0} + {round(v0y,2)}t - {round(0.5*g,2)}t²',
                'range_formula': f'R = v₀cos(θ)·T = {round(range_val,2)} m',
                'max_height_formula': f'H = h₀ + v₀²sin²(θ)/2g = {round(max_height,2)} m',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []

        checks = [
            ('range', 'Range', 30),
            ('max_height', 'Maximum Height', 25),
            ('time_of_flight', 'Time of Flight', 25),
            ('v0x', 'Horizontal Velocity Component', 10),
            ('v0y', 'Vertical Velocity Component', 10),
        ]

        for key, label, max_pts in checks:
            expected_val = expected.get(key, 0)
            student_val = float(submission.get(key, 0))
            if expected_val == 0:
                scores[key] = max_pts
                continue
            error = abs(student_val - expected_val) / abs(expected_val)
            if error <= 0.02:
                pts = max_pts
                feedback.append(f"✅ {label}: Correct! ({student_val})")
            elif error <= 0.05:
                pts = max_pts * 0.8
                feedback.append(f"⚠️ {label}: Close but small rounding error. Expected {expected_val:.3f}, got {student_val:.3f}")
            elif error <= 0.15:
                pts = max_pts * 0.5
                feedback.append(f"❌ {label}: Significant error. Expected {expected_val:.3f}, got {student_val:.3f}")
            else:
                pts = 0
                feedback.append(f"❌ {label}: Incorrect. Expected {expected_val:.3f}, got {student_val:.3f}. Review the formula.")
            scores[key] = pts

        total = sum(scores.values())
        return {'score': round(total, 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class SimplePendulumExperiment:
    name = "Simple Pendulum & SHM"
    discipline = "physics"
    experiment_type = "simple_pendulum"
    difficulty = "beginner"
    form_level = "Form 3"
    topic = "Waves & Simple Harmonic Motion"
    learning_objectives = [
        "Determine the relationship between period and pendulum length",
        "Calculate gravitational acceleration g from pendulum data",
        "Understand simple harmonic motion characteristics",
        "Plot T² vs L and determine g from the gradient",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'length', 'label': 'String Length (m)', 'type': 'range',
             'min': 0.1, 'max': 2.0, 'default': 1.0, 'step': 0.05, 'unit': 'm'},
            {'name': 'amplitude', 'label': 'Amplitude (°)', 'type': 'range',
             'min': 1, 'max': 15, 'default': 5, 'step': 1, 'unit': '°'},
            {'name': 'num_oscillations', 'label': 'Number of Oscillations to Time', 'type': 'range',
             'min': 5, 'max': 50, 'default': 20, 'step': 5, 'unit': ''},
            {'name': 'location', 'label': 'Location', 'type': 'select',
             'options': [
                 {'value': 9.81, 'label': 'Nairobi, Kenya (9.81 m/s²)'},
                 {'value': 9.78, 'label': 'Mombasa, Kenya (9.78 m/s²)'},
                 {'value': 9.83, 'label': 'Nyahururu, Kenya (9.83 m/s²)'},
             ], 'default': 9.81},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        L = float(params.get('length', 1.0))
        g_actual = float(params.get('location', 9.81))
        n = int(params.get('num_oscillations', 20))
        amp_deg = float(params.get('amplitude', 5))

        # Period (small angle approximation)
        T = 2 * math.pi * math.sqrt(L / g_actual)
        total_time = T * n

        # T² vs L data for multiple lengths
        lengths = [i * 0.1 for i in range(2, 22)]
        t2_data = []
        for l in lengths:
            t = 2 * math.pi * math.sqrt(l / g_actual)
            t2_data.append({'L': round(l, 2), 'T': round(t, 4), 'T2': round(t**2, 4)})

        # Gradient of T² vs L = 4π²/g
        gradient = (4 * math.pi**2) / g_actual

        # Pendulum motion data
        motion = []
        for i in range(101):
            t_val = (T / 100) * i
            theta = math.radians(amp_deg) * math.cos(2 * math.pi * t_val / T)
            motion.append({'t': round(t_val, 4), 'theta': round(math.degrees(theta), 4)})

        return {
            'success': True,
            'measurements': {
                'period': round(T, 4),
                'total_time': round(total_time, 3),
                'frequency': round(1/T, 4),
                'angular_frequency': round(2*math.pi/T, 4),
                'gradient_T2_L': round(gradient, 4),
                'g_from_gradient': round(4 * math.pi**2 / gradient, 4),
            },
            't2_vs_L_data': t2_data,
            'motion_data': motion,
            'equations': {
                'period': f'T = 2π√(L/g) = 2π√({L}/{g_actual}) = {round(T,4)} s',
                'g_from_graph': f'g = 4π²/gradient = 4π²/{round(gradient,4)} = {round(4*math.pi**2/gradient,4)} m/s²',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []

        checks = [
            ('period', 'Period T', 35),
            ('total_time', 'Total Time for n Oscillations', 25),
            ('frequency', 'Frequency f', 20),
            ('g_from_gradient', 'Calculated g from graph', 20),
        ]

        for key, label, max_pts in checks:
            expected_val = expected.get(key, 0)
            student_val = float(submission.get(key, 0))
            if expected_val == 0:
                scores[key] = max_pts
                continue
            error = abs(student_val - expected_val) / abs(expected_val)
            if error <= 0.02:
                pts = max_pts
                feedback.append(f"✅ {label}: Excellent! ({student_val})")
            elif error <= 0.05:
                pts = max_pts * 0.75
                feedback.append(f"⚠️ {label}: Almost correct. Expected {expected_val:.4f}")
            else:
                pts = 0
                feedback.append(f"❌ {label}: Incorrect. Expected {expected_val:.4f}, got {student_val}")
            scores[key] = pts

        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class OhmsLawExperiment:
    name = "Ohm's Law & Electrical Circuits"
    discipline = "physics"
    experiment_type = "ohms_law"
    difficulty = "beginner"
    form_level = "Form 2"
    topic = "Current Electricity"
    learning_objectives = [
        "Verify Ohm's Law: V = IR",
        "Plot I-V characteristics for ohmic and non-ohmic conductors",
        "Calculate resistance from the gradient of V-I graph",
        "Analyse series and parallel circuit configurations",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'resistance', 'label': 'Resistance (Ω)', 'type': 'range',
             'min': 10, 'max': 1000, 'default': 100, 'step': 10, 'unit': 'Ω'},
            {'name': 'max_voltage', 'label': 'Maximum Voltage (V)', 'type': 'range',
             'min': 1, 'max': 24, 'default': 12, 'step': 1, 'unit': 'V'},
            {'name': 'circuit_type', 'label': 'Circuit Type', 'type': 'select',
             'options': [
                 {'value': 'series', 'label': 'Series Circuit (R1 + R2)'},
                 {'value': 'parallel', 'label': 'Parallel Circuit (R1 ∥ R2)'},
                 {'value': 'single', 'label': 'Single Resistor'},
             ], 'default': 'single'},
            {'name': 'r2', 'label': 'Second Resistor R2 (Ω)', 'type': 'range',
             'min': 10, 'max': 1000, 'default': 200, 'step': 10, 'unit': 'Ω'},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        R1 = float(params.get('resistance', 100))
        R2 = float(params.get('r2', 200))
        V_max = float(params.get('max_voltage', 12))
        circuit = params.get('circuit_type', 'single')

        if circuit == 'series':
            R_total = R1 + R2
        elif circuit == 'parallel':
            R_total = (R1 * R2) / (R1 + R2)
        else:
            R_total = R1

        # I-V data points (with slight noise for realism)
        iv_data = []
        voltages = [round(V_max * i / 10, 2) for i in range(11)]
        for V in voltages:
            I = V / R_total
            iv_data.append({'V': V, 'I': round(I, 6), 'I_mA': round(I * 1000, 4)})

        # Power dissipation data
        V_op = V_max  # Operating voltage
        I_op = V_op / R_total
        P = V_op * I_op

        return {
            'success': True,
            'measurements': {
                'R_total': round(R_total, 3),
                'current_at_max_V': round(V_max / R_total, 6),
                'current_mA': round(V_max / R_total * 1000, 4),
                'power_dissipated': round(P, 4),
                'gradient_V_I': round(R_total, 3),
            },
            'iv_data': iv_data,
            'circuit_info': {
                'R1': R1, 'R2': R2,
                'type': circuit,
                'R_total': round(R_total, 3),
            },
            'equations': {
                'ohms_law': f'V = IR → I = V/R = {V_max}/{round(R_total,2)} = {round(V_max/R_total,4)} A',
                'power': f'P = VI = {V_max} × {round(V_max/R_total,4)} = {round(P,4)} W',
                'resistance_type': f'R_total = {round(R_total,3)} Ω ({circuit})',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []

        checks = [
            ('R_total', 'Total Resistance', 35),
            ('current_mA', 'Current (mA)', 30),
            ('power_dissipated', 'Power Dissipated', 20),
            ('gradient_V_I', 'Gradient of V-I Graph (= R)', 15),
        ]

        for key, label, max_pts in checks:
            expected_val = expected.get(key, 0)
            student_val = float(submission.get(key, 0))
            if expected_val == 0:
                scores[key] = max_pts; continue
            error = abs(student_val - expected_val) / abs(expected_val)
            if error <= 0.03:
                pts = max_pts
                feedback.append(f"✅ {label}: Correct!")
            elif error <= 0.1:
                pts = max_pts * 0.7
                feedback.append(f"⚠️ {label}: Minor error. Expected {expected_val:.4f}")
            else:
                pts = 0
                feedback.append(f"❌ {label}: Wrong. Expected {expected_val:.4f}, got {student_val}")
            scores[key] = pts

        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class SnellsLawExperiment:
    name = "Snell's Law & Refraction of Light"
    discipline = "physics"
    experiment_type = "snells_law"
    difficulty = "intermediate"
    form_level = "Form 3"
    topic = "Geometric Optics"
    learning_objectives = [
        "State and apply Snell's Law: n₁sin(θ₁) = n₂sin(θ₂)",
        "Determine the refractive index of a medium",
        "Calculate the critical angle and understand total internal reflection",
        "Plot sin(i) vs sin(r) and determine refractive index from gradient",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'medium', 'label': 'Refracting Medium', 'type': 'select',
             'options': [
                 {'value': 1.50, 'label': 'Glass (n = 1.50)'},
                 {'value': 1.33, 'label': 'Water (n = 1.33)'},
                 {'value': 1.46, 'label': 'Perspex (n = 1.46)'},
                 {'value': 2.42, 'label': 'Diamond (n = 2.42)'},
             ], 'default': 1.50},
            {'name': 'incident_angle', 'label': 'Incident Angle (°)', 'type': 'range',
             'min': 5, 'max': 85, 'default': 30, 'step': 5, 'unit': '°'},
            {'name': 'medium2', 'label': 'Second Medium', 'type': 'select',
             'options': [
                 {'value': 1.0, 'label': 'Air (n = 1.00)'},
                 {'value': 1.33, 'label': 'Water (n = 1.33)'},
             ], 'default': 1.0},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        n1 = float(params.get('medium2', 1.0))  # incident medium
        n2 = float(params.get('medium', 1.50))  # refracting medium
        theta_i = float(params.get('incident_angle', 30))

        theta_i_rad = math.radians(theta_i)
        sin_r = (n1 / n2) * math.sin(theta_i_rad)

        if abs(sin_r) > 1:
            # Total internal reflection
            return {
                'success': True,
                'total_internal_reflection': True,
                'measurements': {'incident_angle': theta_i, 'refracted_angle': None, 'n2_calculated': n2},
                'sin_table': [],
            }

        theta_r = math.degrees(math.asin(sin_r))

        # Critical angle (from denser to less dense)
        n_dense = max(n1, n2)
        n_less = min(n1, n2)
        critical_angle = math.degrees(math.asin(n_less / n_dense))

        # Data table: various incident angles
        sin_table = []
        for angle in range(10, 90, 5):
            sr = (n1 / n2) * math.sin(math.radians(angle))
            if abs(sr) <= 1:
                rr = math.degrees(math.asin(sr))
                sin_table.append({
                    'i': angle,
                    'r': round(rr, 2),
                    'sin_i': round(math.sin(math.radians(angle)), 4),
                    'sin_r': round(sr, 4),
                })

        # Gradient of sin(i) vs sin(r) = n2/n1
        gradient = n2 / n1

        return {
            'success': True,
            'total_internal_reflection': False,
            'measurements': {
                'incident_angle': theta_i,
                'refracted_angle': round(theta_r, 3),
                'sin_i': round(math.sin(theta_i_rad), 4),
                'sin_r': round(sin_r, 4),
                'refractive_index': round(n2, 4),
                'critical_angle': round(critical_angle, 3),
                'gradient_sin_graph': round(gradient, 4),
            },
            'sin_table': sin_table,
            'equations': {
                'snells_law': f'n₁sin(θ₁) = n₂sin(θ₂) → {n1}×sin({theta_i}°) = {n2}×sin(θ₂)',
                'refracted': f'θ₂ = {round(theta_r,3)}°',
                'critical_angle': f'θc = sin⁻¹({round(n_less/n_dense,4)}) = {round(critical_angle,3)}°',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []

        checks = [
            ('refracted_angle', 'Refracted Angle', 30),
            ('refractive_index', 'Refractive Index', 30),
            ('critical_angle', 'Critical Angle', 25),
            ('gradient_sin_graph', 'Gradient of sin(i) vs sin(r)', 15),
        ]
        for key, label, max_pts in checks:
            expected_val = expected.get(key)
            if expected_val is None:
                scores[key] = max_pts; continue
            student_val = float(submission.get(key, 0))
            error = abs(student_val - expected_val) / abs(expected_val) if expected_val != 0 else 0
            if error <= 0.02:
                pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif error <= 0.08:
                pts = max_pts * 0.7; feedback.append(f"⚠️ {label}: Close. Expected {expected_val:.3f}")
            else:
                pts = 0; feedback.append(f"❌ {label}: Expected {expected_val:.3f}, got {student_val}")
            scores[key] = pts

        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class PhotoelectricEffectExperiment:
    name = "Photoelectric Effect"
    discipline = "physics"
    experiment_type = "photoelectric_effect"
    difficulty = "advanced"
    form_level = "Form 4 / University"
    topic = "Modern Physics & Quantum Theory"
    learning_objectives = [
        "Explain the photoelectric effect using the photon model",
        "Calculate the work function and threshold frequency",
        "Determine Planck's constant from stopping potential data",
        "Analyse the relationship between frequency and stopping potential",
    ]

    PLANCK_H = 6.626e-34  # J·s
    ELECTRON_CHARGE = 1.602e-19  # C
    SPEED_OF_LIGHT = 3e8  # m/s

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'metal', 'label': 'Metal Surface', 'type': 'select',
             'options': [
                 {'value': 'caesium', 'label': 'Caesium (φ = 2.1 eV)'},
                 {'value': 'sodium', 'label': 'Sodium (φ = 2.3 eV)'},
                 {'value': 'potassium', 'label': 'Potassium (φ = 2.3 eV)'},
                 {'value': 'zinc', 'label': 'Zinc (φ = 4.3 eV)'},
                 {'value': 'copper', 'label': 'Copper (φ = 4.5 eV)'},
             ], 'default': 'caesium'},
            {'name': 'frequency_THz', 'label': 'Light Frequency (THz)', 'type': 'range',
             'min': 400, 'max': 1200, 'default': 700, 'step': 10, 'unit': 'THz'},
            {'name': 'intensity', 'label': 'Light Intensity (W/m²)', 'type': 'range',
             'min': 100, 'max': 1000, 'default': 500, 'step': 50, 'unit': 'W/m²'},
        ]

    WORK_FUNCTIONS = {
        'caesium': 2.1, 'sodium': 2.3, 'potassium': 2.3,
        'zinc': 4.3, 'copper': 4.5
    }

    @staticmethod
    def run(params: Dict) -> Dict:
        metal = params.get('metal', 'caesium')
        f_THz = float(params.get('frequency_THz', 700))
        intensity = float(params.get('intensity', 500))
        h = PhotoelectricEffectExperiment.PLANCK_H
        e = PhotoelectricEffectExperiment.ELECTRON_CHARGE

        phi_eV = PhotoelectricEffectExperiment.WORK_FUNCTIONS.get(metal, 2.1)
        phi_J = phi_eV * e

        f = f_THz * 1e12  # Hz
        f0 = phi_J / h  # threshold frequency
        wavelength_nm = round((3e8 / f) * 1e9, 2)

        photon_energy_J = h * f
        photon_energy_eV = photon_energy_J / e

        # Check if photoelectric effect occurs
        if f < f0:
            KE_max_eV = 0
            stopping_V = 0
            emission = False
        else:
            KE_max_J = photon_energy_J - phi_J
            KE_max_eV = KE_max_J / e
            stopping_V = KE_max_eV  # V_s = KE_max / e
            emission = True

        # f vs stopping potential data (for graph)
        freq_data = []
        for f_t in range(500, 1200, 50):
            f_hz = f_t * 1e12
            if f_hz > f0:
                KE = h * f_hz - phi_J
                Vs = KE / e
                freq_data.append({'f_THz': f_t, 'Vs': round(Vs, 4), 'KE_eV': round(KE/e, 4)})

        return {
            'success': True,
            'emission': emission,
            'measurements': {
                'photon_energy_eV': round(photon_energy_eV, 4),
                'work_function_eV': phi_eV,
                'threshold_frequency_THz': round(f0 / 1e12, 2),
                'wavelength_nm': wavelength_nm,
                'KE_max_eV': round(KE_max_eV, 4),
                'stopping_potential_V': round(stopping_V, 4),
            },
            'freq_vs_Vs_data': freq_data,
            'equations': {
                'photon_energy': f'E = hf = {h:.3e} × {f:.3e} = {photon_energy_eV:.4f} eV',
                'einstein': f'KE_max = hf - φ = {photon_energy_eV:.4f} - {phi_eV} = {KE_max_eV:.4f} eV',
                'stopping_V': f'eV_s = KE_max → V_s = {stopping_V:.4f} V',
                'threshold': f'f₀ = φ/h = {phi_eV}×{e:.3e}/{h:.3e} = {round(f0/1e12,2)} THz',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []

        checks = [
            ('photon_energy_eV', 'Photon Energy (eV)', 25),
            ('threshold_frequency_THz', 'Threshold Frequency', 25),
            ('KE_max_eV', 'Maximum KE of Photoelectrons', 25),
            ('stopping_potential_V', 'Stopping Potential', 25),
        ]
        for key, label, max_pts in checks:
            expected_val = expected.get(key, 0)
            student_val = float(submission.get(key, 0))
            if expected_val == 0:
                scores[key] = max_pts if student_val == 0 else 0; continue
            error = abs(student_val - expected_val) / abs(expected_val)
            if error <= 0.03:
                pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif error <= 0.1:
                pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Minor error. Expected {expected_val:.4f}")
            else:
                pts = 0; feedback.append(f"❌ {label}: Expected {expected_val:.4f}, got {student_val}")
            scores[key] = pts

        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


# Registry
PHYSICS_EXPERIMENTS = {
    'projectile_motion': ProjectileMotionExperiment,
    'simple_pendulum': SimplePendulumExperiment,
    'ohms_law': OhmsLawExperiment,
    'snells_law': SnellsLawExperiment,
    'photoelectric_effect': PhotoelectricEffectExperiment,
}
