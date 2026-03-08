"""
Chemistry Experiments — Kenya KNEC/CBC Curriculum
Form 1-4 & University Level

Experiments:
1. Acid-Base Titration (Form 3/4 - Volumetric Analysis)
2. Electrolysis of Brine (Form 3 - Electrochemistry)
3. Enthalpy of Neutralisation (Form 4 - Thermochemistry)
4. Rate of Reaction (Form 4 - Chemical Kinetics)
5. Molar Mass by Victor Meyer's Method (University - Physical Chemistry)
"""

import math
from typing import Dict, Any, List, Optional


class AcidBaseTitrationExperiment:
    name = "Acid-Base Titration"
    discipline = "chemistry"
    experiment_type = "acid_base_titration"
    difficulty = "intermediate"
    form_level = "Form 3/4"
    topic = "Volumetric Analysis"
    learning_objectives = [
        "Perform a standard acid-base titration procedure",
        "Calculate the concentration of an unknown solution",
        "Identify the equivalence point from a titration curve",
        "Apply stoichiometry to volumetric calculations",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'acid', 'label': 'Acid (Burette)', 'type': 'select',
             'options': [
                 {'value': 'HCl', 'label': 'Hydrochloric Acid (HCl)'},
                 {'value': 'H2SO4', 'label': 'Sulphuric Acid (H₂SO₄)'},
                 {'value': 'HNO3', 'label': 'Nitric Acid (HNO₃)'},
             ], 'default': 'HCl'},
            {'name': 'acid_conc', 'label': 'Acid Concentration (mol/dm³)', 'type': 'range',
             'min': 0.05, 'max': 2.0, 'default': 0.1, 'step': 0.05, 'unit': 'mol/dm³'},
            {'name': 'base', 'label': 'Base (Pipette)', 'type': 'select',
             'options': [
                 {'value': 'NaOH', 'label': 'Sodium Hydroxide (NaOH)'},
                 {'value': 'KOH', 'label': 'Potassium Hydroxide (KOH)'},
                 {'value': 'Na2CO3', 'label': 'Sodium Carbonate (Na₂CO₃)'},
             ], 'default': 'NaOH'},
            {'name': 'base_volume', 'label': 'Base Volume (cm³)', 'type': 'select',
             'options': [
                 {'value': 25.0, 'label': '25.0 cm³'},
                 {'value': 20.0, 'label': '20.0 cm³'},
             ], 'default': 25.0},
            {'name': 'base_conc_unknown', 'label': 'Unknown Base Concentration (mol/dm³)', 'type': 'range',
             'min': 0.05, 'max': 1.0, 'default': 0.12, 'step': 0.01, 'unit': 'mol/dm³'},
        ]

    MOLE_RATIOS = {
        ('HCl', 'NaOH'): 1, ('HCl', 'KOH'): 1,
        ('H2SO4', 'NaOH'): 2, ('H2SO4', 'KOH'): 2,
        ('HNO3', 'NaOH'): 1, ('HNO3', 'KOH'): 1,
        ('HCl', 'Na2CO3'): 2, ('H2SO4', 'Na2CO3'): 1,
    }

    @staticmethod
    def run(params: Dict) -> Dict:
        acid = params.get('acid', 'HCl')
        C_acid = float(params.get('acid_conc', 0.1))
        base = params.get('base', 'NaOH')
        V_base = float(params.get('base_volume', 25.0))
        C_base_unknown = float(params.get('base_conc_unknown', 0.12))

        ratio = AcidBaseTitrationExperiment.MOLE_RATIOS.get((acid, base), 1)

        # Titre calculation: C1V1/n1 = C2V2/n2
        V_acid_titre = (C_base_unknown * V_base * ratio) / C_acid

        # Average titre (simulate 3 readings)
        titre_runs = [
            round(V_acid_titre + 0.10, 2),
            round(V_acid_titre - 0.05, 2),
            round(V_acid_titre, 2),
        ]
        concordant = [titre_runs[1], titre_runs[2]]
        avg_titre = round(sum(concordant) / len(concordant), 2)

        # Calculated concentration using average
        C_calculated = (C_acid * avg_titre) / (V_base * ratio)

        # pH curve data
        ph_curve = []
        for v in range(0, int(V_acid_titre * 2) + 5):
            moles_base = C_base_unknown * V_base / 1000
            moles_acid_added = C_acid * v / 1000
            moles_reacted = moles_acid_added / ratio
            excess = moles_base - moles_reacted
            total_vol = (V_base + v) / 1000
            if excess > 0.0001:
                OH_conc = excess / total_vol
                pH = 14 + math.log10(OH_conc)
            elif excess < -0.0001:
                H_conc = (-excess * ratio) / total_vol
                pH = -math.log10(H_conc)
            else:
                pH = 7.0
            ph_curve.append({'V_acid': v, 'pH': round(max(0, min(14, pH)), 2)})

        # Products of neutralisation
        products = {
            ('HCl', 'NaOH'): 'NaCl + H₂O',
            ('HCl', 'KOH'): 'KCl + H₂O',
            ('H2SO4', 'NaOH'): 'Na₂SO₄ + H₂O',
            ('HNO3', 'NaOH'): 'NaNO₃ + H₂O',
            ('HCl', 'Na2CO3'): 'NaCl + H₂O + CO₂',
        }.get((acid, base), 'Salt + Water')

        return {
            'success': True,
            'measurements': {
                'titre_1': titre_runs[0],
                'titre_2': titre_runs[1],
                'titre_3': titre_runs[2],
                'average_titre': avg_titre,
                'concentration_base': round(C_calculated, 4),
                'mole_ratio': ratio,
                'equivalence_point_volume': round(V_acid_titre, 2),
            },
            'ph_curve': ph_curve,
            'equation': f'{acid} + {base} → {products}',
            'formula': f'C₁V₁/n₁ = C₂V₂/n₂',
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []

        checks = [
            ('average_titre', 'Average Titre Volume', 35),
            ('concentration_base', 'Calculated Concentration', 40),
            ('mole_ratio', 'Mole Ratio', 25),
        ]
        for key, label, max_pts in checks:
            expected_val = expected.get(key, 0)
            student_val = float(submission.get(key, 0))
            if expected_val == 0:
                scores[key] = max_pts; continue
            error = abs(student_val - expected_val) / abs(expected_val)
            if error <= 0.02:
                pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif error <= 0.08:
                pts = max_pts * 0.7; feedback.append(f"⚠️ {label}: Nearly right. Expected {expected_val:.4f}")
            else:
                pts = 0; feedback.append(f"❌ {label}: Expected {expected_val:.4f}, got {student_val}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class ElectrolysisExperiment:
    name = "Electrolysis of Brine"
    discipline = "chemistry"
    experiment_type = "electrolysis"
    difficulty = "intermediate"
    form_level = "Form 3"
    topic = "Electrochemistry"
    learning_objectives = [
        "Explain the process of electrolysis using brine as electrolyte",
        "Identify products at anode and cathode",
        "Apply Faraday's Laws to calculate mass deposited",
        "Relate electrolysis to industrial processes (Chlor-alkali process)",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'electrolyte', 'label': 'Electrolyte', 'type': 'select',
             'options': [
                 {'value': 'brine', 'label': 'Brine (NaCl solution)'},
                 {'value': 'CuSO4', 'label': 'Copper(II) Sulphate'},
                 {'value': 'H2SO4', 'label': 'Dilute Sulphuric Acid'},
             ], 'default': 'brine'},
            {'name': 'current', 'label': 'Current (A)', 'type': 'range',
             'min': 0.5, 'max': 5.0, 'default': 2.0, 'step': 0.1, 'unit': 'A'},
            {'name': 'time_min', 'label': 'Time (minutes)', 'type': 'range',
             'min': 5, 'max': 60, 'default': 20, 'step': 5, 'unit': 'min'},
            {'name': 'electrode', 'label': 'Electrode Material', 'type': 'select',
             'options': [
                 {'value': 'carbon', 'label': 'Carbon (Graphite)'},
                 {'value': 'copper', 'label': 'Copper'},
                 {'value': 'platinum', 'label': 'Platinum'},
             ], 'default': 'carbon'},
        ]

    PRODUCTS = {
        'brine': {'cathode': 'H₂ (hydrogen gas)', 'anode': 'Cl₂ (chlorine gas)', 'solution': 'NaOH'},
        'CuSO4': {'cathode': 'Cu (copper deposited)', 'anode': 'O₂ (oxygen gas)', 'solution': 'H₂SO₄ diluted'},
        'H2SO4': {'cathode': 'H₂ (hydrogen gas)', 'anode': 'O₂ (oxygen gas)', 'solution': 'H₂SO₄ concentrated'},
    }

    MOLAR_MASSES = {'brine': 2.016, 'CuSO4': 63.55, 'H2SO4': 2.016}
    N_ELECTRONS = {'brine': 2, 'CuSO4': 2, 'H2SO4': 2}

    @staticmethod
    def run(params: Dict) -> Dict:
        electrolyte = params.get('electrolyte', 'brine')
        I = float(params.get('current', 2.0))
        t_min = float(params.get('time_min', 20))
        t = t_min * 60  # seconds
        F = 96485  # Faraday's constant

        charge = I * t  # Coulombs
        M = ElectrolysisExperiment.MOLAR_MASSES.get(electrolyte, 2.016)
        n_e = ElectrolysisExperiment.N_ELECTRONS.get(electrolyte, 2)

        # Mass deposited (Faraday's first law)
        moles_deposited = charge / (n_e * F)
        mass_g = moles_deposited * M
        volume_gas_L = moles_deposited * 24.0  # at RTP (24 dm³/mol at Kenya conditions ~25°C)

        products = ElectrolysisExperiment.PRODUCTS.get(electrolyte, {})

        # Time vs mass data
        time_mass = []
        for t_step in range(0, int(t_min) + 1, 1):
            m = (I * t_step * 60 * M) / (n_e * F)
            time_mass.append({'time_min': t_step, 'mass_g': round(m, 5)})

        return {
            'success': True,
            'measurements': {
                'charge_coulombs': round(charge, 2),
                'moles_deposited': round(moles_deposited, 6),
                'mass_deposited_g': round(mass_g, 5),
                'volume_gas_L': round(volume_gas_L, 5),
                'faraday_constant': F,
            },
            'products': products,
            'time_mass_data': time_mass,
            'equations': {
                'first_law': f'm = (I×t×M)/(n×F) = ({I}×{t}×{M})/({n_e}×{F}) = {round(mass_g,5)} g',
                'charge': f'Q = It = {I}×{t} = {round(charge,2)} C',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('charge_coulombs', 'Charge (Q = It)', 25),
            ('moles_deposited', 'Moles Deposited', 30),
            ('mass_deposited_g', 'Mass Deposited', 30),
            ('volume_gas_L', 'Volume of Gas at RTP', 15),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0:
                scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.03: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.1: pts = max_pts * 0.7; feedback.append(f"⚠️ {label}: Close. Expected {ev:.5f}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev:.5f}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class EnthalpyNeutralisationExperiment:
    name = "Enthalpy of Neutralisation"
    discipline = "chemistry"
    experiment_type = "enthalpy_neutralisation"
    difficulty = "advanced"
    form_level = "Form 4"
    topic = "Thermochemistry"
    learning_objectives = [
        "Determine the enthalpy change of a neutralisation reaction",
        "Apply Q = mcΔT to calculate heat energy",
        "Calculate molar enthalpy of neutralisation",
        "Compare experimental values with theoretical -57.3 kJ/mol",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'acid', 'label': 'Acid', 'type': 'select',
             'options': [
                 {'value': 'HCl', 'label': 'HCl (strong acid)'},
                 {'value': 'H2SO4', 'label': 'H₂SO₄ (strong acid)'},
                 {'value': 'CH3COOH', 'label': 'CH₃COOH (weak acid)'},
             ], 'default': 'HCl'},
            {'name': 'acid_volume_cm3', 'label': 'Acid Volume (cm³)', 'type': 'range',
             'min': 25, 'max': 100, 'default': 50, 'step': 5, 'unit': 'cm³'},
            {'name': 'base_volume_cm3', 'label': 'Base Volume (cm³)', 'type': 'range',
             'min': 25, 'max': 100, 'default': 50, 'step': 5, 'unit': 'cm³'},
            {'name': 'acid_conc', 'label': 'Acid Concentration (mol/dm³)', 'type': 'range',
             'min': 0.5, 'max': 2.0, 'default': 1.0, 'step': 0.1, 'unit': 'mol/dm³'},
            {'name': 'T_initial', 'label': 'Initial Temperature (°C)', 'type': 'range',
             'min': 20, 'max': 30, 'default': 25, 'step': 0.5, 'unit': '°C'},
        ]

    # Theoretical molar enthalpy (kJ/mol)
    ENTHALPY = {'HCl': -57.3, 'H2SO4': -57.3, 'CH3COOH': -55.2}

    @staticmethod
    def run(params: Dict) -> Dict:
        acid = params.get('acid', 'HCl')
        Va = float(params.get('acid_volume_cm3', 50))
        Vb = float(params.get('base_volume_cm3', 50))
        Ca = float(params.get('acid_conc', 1.0))
        T_i = float(params.get('T_initial', 25))

        delta_H_molar = EnthalpyNeutralisationExperiment.ENTHALPY.get(acid, -57.3)

        # Moles of water formed
        moles_water = (Ca * Va / 1000)  # assuming base is in excess or equal

        # Total volume and mass
        V_total = Va + Vb  # cm³
        mass_g = V_total * 1.0  # assuming density = 1 g/cm³

        # Heat released
        Q_kJ = abs(delta_H_molar) * moles_water
        Q_J = Q_kJ * 1000

        # Temperature rise: Q = mcΔT, c = 4.18 J/g°C
        c = 4.18
        delta_T = Q_J / (mass_g * c)
        T_final = T_i + delta_T

        # Calculated molar enthalpy
        delta_H_calculated = -(Q_kJ / moles_water)

        # Temperature-time profile
        temp_time = []
        for t in range(-3, 16):
            if t < 0:
                T = T_i
            elif t == 0:
                T = T_i + delta_T * 0.95
            else:
                T = T_final - (delta_T * 0.02 * t)  # slow cooling
            temp_time.append({'time_min': t, 'temp_C': round(max(T_i, T), 2)})

        return {
            'success': True,
            'measurements': {
                'moles_water': round(moles_water, 5),
                'delta_T': round(delta_T, 2),
                'T_final': round(T_final, 2),
                'heat_released_J': round(Q_J, 2),
                'heat_released_kJ': round(Q_kJ, 4),
                'molar_enthalpy_kJ_mol': round(delta_H_calculated, 2),
            },
            'temp_time_data': temp_time,
            'theoretical_value': delta_H_molar,
            'equations': {
                'heat': f'Q = mcΔT = {mass_g}×4.18×{round(delta_T,2)} = {round(Q_J,2)} J',
                'molar_enthalpy': f'ΔH = -Q/n = -{round(Q_kJ,4)}/{round(moles_water,5)} = {round(delta_H_calculated,2)} kJ/mol',
                'theoretical': f'Theoretical ΔH (neutralisation) = {delta_H_molar} kJ/mol',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('moles_water', 'Moles of Water Formed', 20),
            ('delta_T', 'Temperature Rise ΔT', 25),
            ('heat_released_kJ', 'Heat Released (kJ)', 25),
            ('molar_enthalpy_kJ_mol', 'Molar Enthalpy of Neutralisation', 30),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0:
                scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.03: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.1: pts = max_pts * 0.7; feedback.append(f"⚠️ {label}: Close. Expected {ev:.4f}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev:.4f}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class RateOfReactionExperiment:
    name = "Rate of Reaction (Thiosulphate & HCl)"
    discipline = "chemistry"
    experiment_type = "rate_of_reaction"
    difficulty = "intermediate"
    form_level = "Form 4"
    topic = "Chemical Kinetics"
    learning_objectives = [
        "Investigate how concentration affects the rate of reaction",
        "Plot 1/t vs concentration to determine rate law",
        "Understand the collision theory explanation for rate factors",
        "Determine the effect of temperature on reaction rate",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'na2s2o3_conc', 'label': 'Na₂S₂O₃ Concentration (mol/dm³)', 'type': 'range',
             'min': 0.02, 'max': 0.20, 'default': 0.10, 'step': 0.01, 'unit': 'mol/dm³'},
            {'name': 'hcl_conc', 'label': 'HCl Concentration (mol/dm³)', 'type': 'range',
             'min': 0.5, 'max': 2.0, 'default': 1.0, 'step': 0.1, 'unit': 'mol/dm³'},
            {'name': 'temperature', 'label': 'Temperature (°C)', 'type': 'range',
             'min': 20, 'max': 60, 'default': 25, 'step': 5, 'unit': '°C'},
            {'name': 'volume', 'label': 'Total Volume (cm³)', 'type': 'range',
             'min': 25, 'max': 100, 'default': 50, 'step': 5, 'unit': 'cm³'},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        C = float(params.get('na2s2o3_conc', 0.10))
        C_HCl = float(params.get('hcl_conc', 1.0))
        T = float(params.get('temperature', 25))
        V = float(params.get('volume', 50))

        # Rate ∝ [Na2S2O3] × temperature factor
        # t ∝ 1/[Na2S2O3], empirical model
        T_factor = 2 ** ((T - 25) / 10)  # doubles every 10°C
        base_time = 120  # seconds at 0.1 mol/dm³, 25°C
        time_to_cross = base_time / (C / 0.10) / T_factor

        rate = 1 / time_to_cross

        # Dilution series
        concentrations = [0.02, 0.04, 0.06, 0.08, 0.10, 0.12, 0.15, 0.18, 0.20]
        rate_data = []
        for c in concentrations:
            t = base_time / (c / 0.10) / T_factor
            rate_data.append({
                'conc': c,
                'time_s': round(t, 1),
                'rate_1_t': round(1 / t, 5),
            })

        # Turbidity/absorbance over time
        turbidity = []
        t_end = time_to_cross
        for i in range(101):
            t_val = (t_end / 100) * i
            turb = min(1.0, (t_val / t_end) ** 1.5)
            turbidity.append({'t': round(t_val, 1), 'turbidity': round(turb, 4)})

        return {
            'success': True,
            'measurements': {
                'time_to_disappear_s': round(time_to_cross, 1),
                'rate': round(rate, 6),
                'concentration': C,
                'temperature': T,
            },
            'rate_data': rate_data,
            'turbidity_data': turbidity,
            'equation': 'Na₂S₂O₃(aq) + 2HCl(aq) → 2NaCl(aq) + H₂O(l) + SO₂(g) + S(s)',
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('time_to_disappear_s', 'Time for Cross to Disappear', 40),
            ('rate', 'Rate of Reaction (1/t)', 40),
            ('concentration', 'Correct Concentration Used', 20),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0:
                scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.05: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.15: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close. Expected {ev:.4f}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev:.4f}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class MolarMassExperiment:
    name = "Molar Mass Determination (Victor Meyer)"
    discipline = "chemistry"
    experiment_type = "molar_mass"
    difficulty = "advanced"
    form_level = "Form 4 / University"
    topic = "Physical Chemistry — Gas Laws"
    learning_objectives = [
        "Apply the ideal gas equation PV = nRT to determine molar mass",
        "Use Victor Meyer's method concept for volatile liquids",
        "Calculate molar mass from experimental gas volume data",
        "Evaluate sources of experimental error",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'substance', 'label': 'Volatile Substance', 'type': 'select',
             'options': [
                 {'value': 'ethanol', 'label': 'Ethanol (C₂H₅OH)', 'M': 46.07},
                 {'value': 'propanone', 'label': 'Propanone (CH₃COCH₃)', 'M': 58.08},
                 {'value': 'trichloromethane', 'label': 'Trichloromethane (CHCl₃)', 'M': 119.38},
                 {'value': 'hexane', 'label': 'Hexane (C₆H₁₄)', 'M': 86.18},
             ], 'default': 'ethanol'},
            {'name': 'mass_g', 'label': 'Mass of Sample (g)', 'type': 'range',
             'min': 0.10, 'max': 1.00, 'default': 0.25, 'step': 0.05, 'unit': 'g'},
            {'name': 'temperature_K', 'label': 'Temperature (K)', 'type': 'range',
             'min': 290, 'max': 380, 'default': 373, 'step': 5, 'unit': 'K'},
            {'name': 'pressure_kPa', 'label': 'Pressure (kPa)', 'type': 'range',
             'min': 95, 'max': 108, 'default': 101.3, 'step': 0.1, 'unit': 'kPa'},
        ]

    MOLAR_MASSES = {'ethanol': 46.07, 'propanone': 58.08, 'trichloromethane': 119.38, 'hexane': 86.18}

    @staticmethod
    def run(params: Dict) -> Dict:
        substance = params.get('substance', 'ethanol')
        m = float(params.get('mass_g', 0.25))
        T = float(params.get('temperature_K', 373))
        P = float(params.get('pressure_kPa', 101.3)) * 1000  # Pa
        R = 8.314  # J/(mol·K)

        M_true = MolarMassExperiment.MOLAR_MASSES.get(substance, 46.07)
        n = m / M_true  # moles

        # Volume from PV = nRT
        V = (n * R * T) / P  # m³
        V_cm3 = V * 1e6  # cm³
        V_dm3 = V * 1000  # dm³

        # Calculate M from PV = nRT → M = mRT/PV
        M_calculated = (m * R * T) / (P * V)  # should equal M_true

        # PV vs n data (varying mass)
        masses = [round(0.05 + 0.05 * i, 2) for i in range(20)]
        pv_data = []
        for mi in masses:
            ni = mi / M_true
            Vi = (ni * R * T) / P
            pv_data.append({'mass_g': mi, 'n_mol': round(ni, 6), 'V_dm3': round(Vi * 1000, 4)})

        return {
            'success': True,
            'measurements': {
                'volume_dm3': round(V_dm3, 4),
                'volume_cm3': round(V_cm3, 2),
                'moles': round(n, 6),
                'molar_mass_calculated': round(M_calculated, 2),
                'molar_mass_true': M_true,
            },
            'pv_data': pv_data,
            'equations': {
                'ideal_gas': f'PV = nRT → V = mRT/MP = {m}×{R}×{T}/({M_true}×{P}) = {round(V_dm3,4)} dm³',
                'molar_mass': f'M = mRT/PV = {round(M_calculated,2)} g/mol',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('moles', 'Moles of Substance', 20),
            ('volume_dm3', 'Volume of Gas (dm³)', 30),
            ('molar_mass_calculated', 'Molar Mass (g/mol)', 50),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0:
                scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.03: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.1: pts = max_pts * 0.7; feedback.append(f"⚠️ {label}: Close. Expected {ev:.4f}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev:.4f}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


CHEMISTRY_EXPERIMENTS = {
    'acid_base_titration': AcidBaseTitrationExperiment,
    'electrolysis': ElectrolysisExperiment,
    'enthalpy_neutralisation': EnthalpyNeutralisationExperiment,
    'rate_of_reaction': RateOfReactionExperiment,
    'molar_mass': MolarMassExperiment,
}
