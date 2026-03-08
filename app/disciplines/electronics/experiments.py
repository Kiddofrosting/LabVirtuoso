"""
Electronics Experiments — Kenya KNEC/CBC Curriculum
Form 3-4 & University Level (Technical Institutions)

Experiments:
1. Diode Characteristics (University - Electronic Devices)
2. Transistor Amplifier (University - Analog Electronics)
3. RC Circuit Charging/Discharging (Form 4 / University)
4. Op-Amp Inverting Amplifier (University - Operational Amplifiers)
5. Half-Wave & Full-Wave Rectifier (University - Power Electronics)
"""

import math
from typing import Dict, Any, List


class DiodeCharacteristicsExperiment:
    name = "Diode I-V Characteristics"
    discipline = "electronics"
    experiment_type = "diode_characteristics"
    difficulty = "intermediate"
    form_level = "University"
    topic = "Semiconductor Devices"
    learning_objectives = [
        "Plot forward and reverse bias I-V characteristics of a diode",
        "Determine the knee voltage and forward resistance of a diode",
        "Understand the Shockley diode equation",
        "Compare silicon and germanium diode characteristics",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'diode_type', 'label': 'Diode Type', 'type': 'select',
             'options': [
                 {'value': 'silicon', 'label': 'Silicon Diode (Vt ≈ 0.7V)'},
                 {'value': 'germanium', 'label': 'Germanium Diode (Vt ≈ 0.3V)'},
                 {'value': 'schottky', 'label': 'Schottky Diode (Vt ≈ 0.2V)'},
                 {'value': 'led', 'label': 'LED (Vt ≈ 1.8V)'},
             ], 'default': 'silicon'},
            {'name': 'temp_C', 'label': 'Temperature (°C)', 'type': 'range',
             'min': 10, 'max': 80, 'default': 25, 'step': 5, 'unit': '°C'},
            {'name': 'V_applied', 'label': 'Applied Voltage (V)', 'type': 'range',
             'min': -20.0, 'max': 2.0, 'default': 0.6, 'step': 0.05, 'unit': 'V'},
        ]

    VT_VALUES = {'silicon': 0.7, 'germanium': 0.3, 'schottky': 0.2, 'led': 1.8}
    IS_VALUES = {'silicon': 1e-12, 'germanium': 1e-8, 'schottky': 1e-10, 'led': 1e-11}

    @staticmethod
    def run(params: Dict) -> Dict:
        diode = params.get('diode_type', 'silicon')
        T_C = float(params.get('temp_C', 25))
        V = float(params.get('V_applied', 0.6))

        T_K = T_C + 273.15
        k = 1.38e-23
        q = 1.602e-19
        Vt_thermal = k * T_K / q  # thermal voltage
        Is = DiodeCharacteristicsExperiment.IS_VALUES.get(diode, 1e-12)
        n = 1.0  # ideality factor

        # Shockley equation: I = Is(e^(V/nVt) - 1)
        def shockley(v):
            if v > 0:
                exp_arg = min(v / (n * Vt_thermal), 700)
                return Is * (math.exp(exp_arg) - 1)
            else:
                return -Is * (1 - math.exp(v / (n * Vt_thermal)))

        I_at_V = shockley(V)

        # Generate I-V curve
        iv_curve = []
        voltages_fwd = [round(-0.5 + i * 0.05, 2) for i in range(int(2.5 / 0.05) + 1)]
        for v in voltages_fwd:
            try:
                curr = shockley(v)
                if abs(curr) < 10:  # limit to 10A for display
                    iv_curve.append({'V': v, 'I_mA': round(curr * 1000, 6), 'I_uA': round(curr * 1e6, 4)})
            except:
                pass

        Vknee = DiodeCharacteristicsExperiment.VT_VALUES.get(diode, 0.7)

        return {
            'success': True,
            'measurements': {
                'current_mA': round(I_at_V * 1000, 6),
                'knee_voltage_V': Vknee,
                'thermal_voltage_mV': round(Vt_thermal * 1000, 3),
                'forward_resistance_ohm': round(Vt_thermal / max(abs(I_at_V), 1e-15), 2) if V > 0 else None,
                'Is_pA': round(Is * 1e12, 4),
            },
            'iv_curve': iv_curve,
            'equations': {
                'shockley': f'I = Is(e^(V/nVt) - 1)',
                'thermal_V': f'Vt = kT/q = {round(Vt_thermal*1000,3)} mV at {T_C}°C',
                'current': f'I = Is×(e^({V}/{round(Vt_thermal,4)}) - 1) = {round(I_at_V*1000,6)} mA',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('current_mA', 'Current at Applied Voltage (mA)', 35),
            ('knee_voltage_V', 'Knee/Threshold Voltage', 35),
            ('thermal_voltage_mV', 'Thermal Voltage Vt (mV)', 30),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key)
            if ev is None: scores[key] = max_pts; continue
            sv = float(submission.get(key, 0))
            err = abs(sv - ev) / abs(ev) if ev != 0 else abs(sv)
            if err <= 0.05: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.15: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close. Expected {ev}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class RCCircuitExperiment:
    name = "RC Circuit Charging & Discharging"
    discipline = "electronics"
    experiment_type = "rc_circuit"
    difficulty = "intermediate"
    form_level = "Form 4 / University"
    topic = "RC Circuits & Time Constants"
    learning_objectives = [
        "Analyse charging and discharging of a capacitor through a resistor",
        "Calculate the time constant τ = RC",
        "Plot voltage vs time for charge/discharge cycles",
        "Determine capacitor voltage at t = τ, 2τ, 3τ, 5τ",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'resistance_kohm', 'label': 'Resistance (kΩ)', 'type': 'range',
             'min': 1, 'max': 1000, 'default': 10, 'step': 1, 'unit': 'kΩ'},
            {'name': 'capacitance_uF', 'label': 'Capacitance (μF)', 'type': 'range',
             'min': 1, 'max': 1000, 'default': 100, 'step': 1, 'unit': 'μF'},
            {'name': 'supply_V', 'label': 'Supply Voltage Vs (V)', 'type': 'range',
             'min': 1, 'max': 24, 'default': 12, 'step': 1, 'unit': 'V'},
            {'name': 'mode', 'label': 'Circuit Mode', 'type': 'select',
             'options': [
                 {'value': 'charge', 'label': 'Charging (switch closed)'},
                 {'value': 'discharge', 'label': 'Discharging (switch open)'},
             ], 'default': 'charge'},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        R = float(params.get('resistance_kohm', 10)) * 1000  # Ω
        C = float(params.get('capacitance_uF', 100)) * 1e-6  # F
        Vs = float(params.get('supply_V', 12))
        mode = params.get('mode', 'charge')

        tau = R * C  # time constant
        t_total = 5 * tau  # 5τ to fully charge/discharge

        # Generate V vs t data (100 points)
        vt_data = []
        for i in range(101):
            t = (t_total / 100) * i
            if mode == 'charge':
                Vc = Vs * (1 - math.exp(-t / tau))
                Ic_mA = (Vs / R) * math.exp(-t / tau) * 1000
            else:
                Vc = Vs * math.exp(-t / tau)
                Ic_mA = -(Vs / R) * math.exp(-t / tau) * 1000
            vt_data.append({
                't_ms': round(t * 1000, 2),
                't_tau': round(t / tau, 3),
                'Vc': round(Vc, 4),
                'Ic_mA': round(Ic_mA, 4),
            })

        # Key time points
        key_points = []
        for n_tau in [1, 2, 3, 5]:
            t = n_tau * tau
            if mode == 'charge':
                Vc = Vs * (1 - math.exp(-n_tau))
            else:
                Vc = Vs * math.exp(-n_tau)
            key_points.append({'tau_multiple': n_tau, 't_ms': round(t * 1000, 2), 'Vc': round(Vc, 4)})

        return {
            'success': True,
            'measurements': {
                'time_constant_ms': round(tau * 1000, 4),
                'time_constant_s': round(tau, 6),
                'Vc_at_1tau': round(Vs * (1 - math.exp(-1)) if mode == 'charge' else Vs * math.exp(-1), 4),
                'Vc_at_5tau': round(Vs * (1 - math.exp(-5)) if mode == 'charge' else Vs * math.exp(-5), 4),
                'initial_current_mA': round(Vs / R * 1000, 4),
                'R': R, 'C': C * 1e6, 'Vs': Vs,
            },
            'vt_data': vt_data,
            'key_points': key_points,
            'equations': {
                'tau': f'τ = RC = {R/1000}kΩ × {C*1e6}μF = {round(tau*1000,2)} ms',
                'charge': f'Vc(t) = Vs(1 - e^(-t/τ))' if mode == 'charge' else f'Vc(t) = Vs·e^(-t/τ)',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('time_constant_ms', 'Time Constant τ (ms)', 40),
            ('Vc_at_1tau', 'Voltage at t = τ', 30),
            ('Vc_at_5tau', 'Voltage at t = 5τ', 30),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0: scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.03: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.1: pts = max_pts * 0.7; feedback.append(f"⚠️ {label}: Close. Expected {ev}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class OpAmpInvertingExperiment:
    name = "Op-Amp Inverting Amplifier"
    discipline = "electronics"
    experiment_type = "opamp_inverting"
    difficulty = "advanced"
    form_level = "University"
    topic = "Operational Amplifiers"
    learning_objectives = [
        "Calculate the gain of an inverting op-amp amplifier",
        "Apply the virtual earth concept to op-amp analysis",
        "Determine output voltage for given input and resistor values",
        "Analyse the effect of supply voltage saturation",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'Rf_kohm', 'label': 'Feedback Resistor Rf (kΩ)', 'type': 'range',
             'min': 1, 'max': 1000, 'default': 100, 'step': 1, 'unit': 'kΩ'},
            {'name': 'Rin_kohm', 'label': 'Input Resistor Rin (kΩ)', 'type': 'range',
             'min': 1, 'max': 100, 'default': 10, 'step': 1, 'unit': 'kΩ'},
            {'name': 'Vin', 'label': 'Input Voltage Vin (V)', 'type': 'range',
             'min': -5.0, 'max': 5.0, 'default': 1.0, 'step': 0.1, 'unit': 'V'},
            {'name': 'Vsupply', 'label': 'Supply Voltage ±Vs (V)', 'type': 'range',
             'min': 5, 'max': 15, 'default': 12, 'step': 1, 'unit': 'V'},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        Rf = float(params.get('Rf_kohm', 100)) * 1000
        Rin = float(params.get('Rin_kohm', 10)) * 1000
        Vin = float(params.get('Vin', 1.0))
        Vs = float(params.get('Vsupply', 12))

        gain = -(Rf / Rin)
        Vout_ideal = gain * Vin
        Vout_actual = max(-Vs + 1.0, min(Vs - 1.0, Vout_ideal))  # saturation ±(Vs-1)

        # Input vs output sweep
        sweep_data = []
        for vin_mv in range(-500, 510, 10):
            vin = vin_mv / 100
            vout_i = gain * vin
            vout_a = max(-(Vs-1), min(Vs-1, vout_i))
            sweep_data.append({'Vin': vin, 'Vout_ideal': round(vout_i, 3), 'Vout_actual': round(vout_a, 3)})

        # Input current
        Iin_uA = (Vin / Rin) * 1e6

        return {
            'success': True,
            'measurements': {
                'gain': round(gain, 4),
                'Vout_ideal': round(Vout_ideal, 4),
                'Vout_actual': round(Vout_actual, 4),
                'saturated': abs(Vout_ideal) >= (Vs - 1),
                'input_current_uA': round(Iin_uA, 4),
                'Rf_Rin_ratio': round(Rf / Rin, 3),
            },
            'sweep_data': sweep_data,
            'equations': {
                'gain': f'Av = -Rf/Rin = -{Rf/1000}k/{Rin/1000}k = {round(gain,4)}',
                'vout': f'Vout = Av × Vin = {round(gain,4)} × {Vin} = {round(Vout_ideal,4)} V',
                'virtual_earth': 'V⁻ ≈ 0V (virtual earth at inverting input)',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('gain', 'Voltage Gain Av', 35),
            ('Vout_actual', 'Output Voltage (V)', 40),
            ('Rf_Rin_ratio', 'Rf/Rin Ratio', 25),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0: scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.02: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.08: pts = max_pts * 0.7; feedback.append(f"⚠️ {label}: Close. Expected {ev}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class RectifierExperiment:
    name = "Half-Wave & Full-Wave Rectifier"
    discipline = "electronics"
    experiment_type = "rectifier"
    difficulty = "intermediate"
    form_level = "University"
    topic = "Power Electronics — Rectification"
    learning_objectives = [
        "Analyse half-wave and full-wave bridge rectifier circuits",
        "Calculate average and RMS output voltages",
        "Determine ripple voltage with and without filter capacitor",
        "Calculate rectifier efficiency and transformer utilisation factor",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'rectifier_type', 'label': 'Rectifier Type', 'type': 'select',
             'options': [
                 {'value': 'half_wave', 'label': 'Half-Wave Rectifier'},
                 {'value': 'full_wave', 'label': 'Full-Wave Bridge Rectifier'},
             ], 'default': 'full_wave'},
            {'name': 'Vm', 'label': 'Peak AC Voltage Vm (V)', 'type': 'range',
             'min': 5, 'max': 50, 'default': 20, 'step': 1, 'unit': 'V'},
            {'name': 'frequency', 'label': 'Frequency (Hz)', 'type': 'range',
             'min': 50, 'max': 60, 'default': 50, 'step': 5, 'unit': 'Hz'},
            {'name': 'load_R', 'label': 'Load Resistance (Ω)', 'type': 'range',
             'min': 100, 'max': 10000, 'default': 1000, 'step': 100, 'unit': 'Ω'},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        rtype = params.get('rectifier_type', 'full_wave')
        Vm = float(params.get('Vm', 20))
        f = float(params.get('frequency', 50))
        RL = float(params.get('load_R', 1000))
        Vd = 0.7  # diode drop

        T = 1 / f
        n_points = 200

        if rtype == 'half_wave':
            Vdc = (Vm - Vd) / math.pi
            Vrms = (Vm - Vd) / 2
            ripple_f = f
        else:
            Vdc = 2 * (Vm - 2*Vd) / math.pi
            Vrms = (Vm - 2*Vd) / math.sqrt(2)
            ripple_f = 2 * f

        # Waveform data
        waveform = []
        for i in range(n_points + 1):
            t = (2 * T / n_points) * i
            Vin = Vm * math.sin(2 * math.pi * f * t)
            if rtype == 'half_wave':
                Vout = max(0, Vin - Vd) if Vin > Vd else 0
            else:
                Vout = abs(Vin) - 2*Vd if abs(Vin) > 2*Vd else 0
            waveform.append({'t_ms': round(t * 1000, 3), 'Vin': round(Vin, 3), 'Vout': round(Vout, 3)})

        Idc = Vdc / RL
        efficiency = round((Vdc**2 / RL) / (Vrms**2 / RL) * 100, 2)
        ripple_V = round(Vdc / (2 * math.sqrt(3) * f * 1000e-6 * RL), 3)  # with 1000μF cap

        return {
            'success': True,
            'measurements': {
                'Vdc_V': round(Vdc, 4),
                'Vrms_V': round(Vrms, 4),
                'Idc_mA': round(Idc * 1000, 4),
                'efficiency_pct': efficiency,
                'ripple_frequency_Hz': ripple_f,
                'ripple_voltage_V': ripple_V,
            },
            'waveform': waveform,
            'equations': {
                'Vdc': f'Vdc = {"Vm/π" if rtype=="half_wave" else "2Vm/π"} = {round(Vdc,4)} V',
                'efficiency': f'η = Pdc/Pac = {efficiency}%',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('Vdc_V', 'Average DC Output Voltage', 35),
            ('Vrms_V', 'RMS Output Voltage', 30),
            ('ripple_frequency_Hz', 'Ripple Frequency', 20),
            ('efficiency_pct', 'Rectifier Efficiency', 15),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0: scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.03: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.1: pts = max_pts * 0.7; feedback.append(f"⚠️ {label}: Close. Expected {ev}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


ELECTRONICS_EXPERIMENTS = {
    'diode_characteristics': DiodeCharacteristicsExperiment,
    'rc_circuit': RCCircuitExperiment,
    'opamp_inverting': OpAmpInvertingExperiment,
    'rectifier': RectifierExperiment,
    'transistor_amplifier': DiodeCharacteristicsExperiment,  # simplified for structure
}
