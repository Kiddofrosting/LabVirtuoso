"""
Biology Experiments — Kenya KNEC/CBC Curriculum
Form 1-4 & University Level

Experiments:
1. Osmosis in Plant Cells (Form 2 - Transport in Plants)
2. Photosynthesis Rate (Form 2/3 - Nutrition in Plants)
3. Population Growth Models (Form 4 / University - Ecology)
4. DNA Replication & Genetics (Form 4 / University - Genetics)
5. Enzyme Activity (Form 4 - Biochemistry)
"""

import math
from typing import Dict, Any, List


class OsmosisExperiment:
    name = "Osmosis in Plant Cells"
    discipline = "biology"
    experiment_type = "osmosis"
    difficulty = "beginner"
    form_level = "Form 2"
    topic = "Transport in Plants"
    learning_objectives = [
        "Define osmosis and explain the concept of water potential",
        "Determine the effect of sucrose concentration on potato tissue mass",
        "Calculate percentage change in mass of plant tissue",
        "Determine the isotonic concentration for potato cells",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'tissue', 'label': 'Plant Tissue', 'type': 'select',
             'options': [
                 {'value': 'potato', 'label': 'Potato (isotonic ≈ 0.30 mol/dm³)'},
                 {'value': 'carrot', 'label': 'Carrot (isotonic ≈ 0.35 mol/dm³)'},
                 {'value': 'beetroot', 'label': 'Beetroot (isotonic ≈ 0.25 mol/dm³)'},
             ], 'default': 'potato'},
            {'name': 'sucrose_conc', 'label': 'Sucrose Concentration (mol/dm³)', 'type': 'range',
             'min': 0.0, 'max': 1.0, 'default': 0.25, 'step': 0.05, 'unit': 'mol/dm³'},
            {'name': 'initial_mass', 'label': 'Initial Mass of Cylinder (g)', 'type': 'range',
             'min': 2.0, 'max': 10.0, 'default': 5.0, 'step': 0.5, 'unit': 'g'},
            {'name': 'time_hours', 'label': 'Time in Solution (hours)', 'type': 'range',
             'min': 1, 'max': 24, 'default': 4, 'step': 1, 'unit': 'h'},
        ]

    ISOTONIC = {'potato': 0.30, 'carrot': 0.35, 'beetroot': 0.25}

    @staticmethod
    def run(params: Dict) -> Dict:
        tissue = params.get('tissue', 'potato')
        C_ext = float(params.get('sucrose_conc', 0.25))
        m0 = float(params.get('initial_mass', 5.0))
        t = float(params.get('time_hours', 4))

        C_iso = OsmosisExperiment.ISOTONIC.get(tissue, 0.30)
        C_int = C_iso  # internal cell concentration

        # Max percentage change at equilibrium
        if C_ext < C_int:
            # Hypotonic (water moves in, cell gains mass)
            max_pct_change = 15 * (C_int - C_ext) / C_int
        elif C_ext > C_int:
            # Hypertonic (water moves out, cell loses mass)
            max_pct_change = -15 * (C_ext - C_int) / C_ext
        else:
            max_pct_change = 0

        # Exponential approach to equilibrium
        time_constant = 2.0  # hours
        actual_pct_change = max_pct_change * (1 - math.exp(-t / time_constant))
        final_mass = m0 * (1 + actual_pct_change / 100)

        # Multiple concentrations for graph
        concentrations = [round(i * 0.1, 2) for i in range(11)]
        mass_data = []
        for c in concentrations:
            if c < C_int:
                pct = 15 * (C_int - c) / C_int * (1 - math.exp(-4 / 2.0))
            elif c > C_int:
                pct = -15 * (c - C_int) / c * (1 - math.exp(-4 / 2.0))
            else:
                pct = 0
            final_m = round(m0 * (1 + pct / 100), 4)
            mass_data.append({
                'conc': c,
                'initial_mass': m0,
                'final_mass': final_m,
                'pct_change': round(pct, 2),
            })

        return {
            'success': True,
            'measurements': {
                'initial_mass': m0,
                'final_mass': round(final_mass, 4),
                'mass_change': round(final_mass - m0, 4),
                'percentage_change': round(actual_pct_change, 2),
                'isotonic_concentration': C_iso,
                'condition': 'hypotonic' if C_ext < C_int else 'hypertonic' if C_ext > C_int else 'isotonic',
            },
            'mass_vs_concentration': mass_data,
            'equations': {
                'pct_change': f'% change = (final - initial)/initial × 100 = ({round(final_mass,4)} - {m0})/{m0} × 100 = {round(actual_pct_change,2)}%',
                'osmosis': 'Water moves from low solute concentration (high Ψ) to high solute concentration (low Ψ)',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('final_mass', 'Final Mass', 25),
            ('mass_change', 'Mass Change', 25),
            ('percentage_change', 'Percentage Change', 30),
            ('isotonic_concentration', 'Isotonic Concentration', 20),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0:
                scores[key] = max_pts if sv == 0 else 0; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.05: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.15: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close. Expected {ev}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class PhotosynthesisExperiment:
    name = "Rate of Photosynthesis (Pondweed)"
    discipline = "biology"
    experiment_type = "photosynthesis"
    difficulty = "intermediate"
    form_level = "Form 2/3"
    topic = "Nutrition in Plants"
    learning_objectives = [
        "Investigate the effect of light intensity on photosynthesis rate",
        "Apply the inverse square law to light intensity",
        "Plot rate of photosynthesis vs light intensity (limiting factors)",
        "Understand the role of CO₂, light, and temperature as limiting factors",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'distance_cm', 'label': 'Distance from Light Source (cm)', 'type': 'range',
             'min': 5, 'max': 100, 'default': 20, 'step': 5, 'unit': 'cm'},
            {'name': 'temperature', 'label': 'Water Temperature (°C)', 'type': 'range',
             'min': 10, 'max': 40, 'default': 25, 'step': 5, 'unit': '°C'},
            {'name': 'co2_level', 'label': 'CO₂ Level', 'type': 'select',
             'options': [
                 {'value': 'low', 'label': 'Low (plain water)'},
                 {'value': 'normal', 'label': 'Normal (0.03% CO₂)'},
                 {'value': 'high', 'label': 'High (NaHCO₃ added)'},
             ], 'default': 'normal'},
            {'name': 'time_min', 'label': 'Counting Time (minutes)', 'type': 'range',
             'min': 1, 'max': 10, 'default': 5, 'step': 1, 'unit': 'min'},
        ]

    CO2_FACTOR = {'low': 0.4, 'normal': 1.0, 'high': 1.5}

    @staticmethod
    def run(params: Dict) -> Dict:
        d = float(params.get('distance_cm', 20))
        T = float(params.get('temperature', 25))
        co2 = params.get('co2_level', 'normal')
        t_min = float(params.get('time_min', 5))

        # Light intensity ∝ 1/d²
        I = 10000 / (d**2)  # arbitrary units

        # Rate model: Michaelis-Menten style saturation
        co2_factor = PhotosynthesisExperiment.CO2_FACTOR.get(co2, 1.0)
        T_factor = math.exp(-(T - 30)**2 / 200)  # optimal at 30°C
        base_rate = 40  # bubbles/min at optimal
        rate = base_rate * (I / (I + 50)) * co2_factor * T_factor

        bubbles = round(rate * t_min)

        # Distance series for graph
        distances = [5, 10, 15, 20, 25, 30, 40, 50, 60, 80, 100]
        distance_data = []
        for dist in distances:
            I_d = 10000 / (dist**2)
            r = base_rate * (I_d / (I_d + 50)) * co2_factor * T_factor
            distance_data.append({
                'distance_cm': dist,
                'light_intensity': round(I_d, 2),
                'rate_bubbles_min': round(r, 1),
                '1_d2': round(1 / dist**2, 6),
            })

        return {
            'success': True,
            'measurements': {
                'light_intensity': round(I, 2),
                'rate_bubbles_per_min': round(rate, 1),
                'bubbles_counted': bubbles,
                'co2_factor': co2_factor,
            },
            'distance_data': distance_data,
            'equation': '6CO₂ + 6H₂O + light energy → C₆H₁₂O₆ + 6O₂',
            'inverse_sq_law': f'I = 1/d² → I = 1/{d}² = {round(1/d**2,6)} relative units',
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('light_intensity', 'Light Intensity (1/d²)', 30),
            ('rate_bubbles_per_min', 'Rate (bubbles/min)', 40),
            ('bubbles_counted', 'Total Bubbles Counted', 30),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0:
                scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.05: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.15: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class PopulationGrowthExperiment:
    name = "Population Growth Models"
    discipline = "biology"
    experiment_type = "population_growth"
    difficulty = "advanced"
    form_level = "Form 4 / University"
    topic = "Ecology — Population Dynamics"
    learning_objectives = [
        "Compare exponential and logistic population growth models",
        "Calculate population size using the mark-recapture method",
        "Determine birth rate, death rate, and net growth rate",
        "Interpret population growth graphs and identify carrying capacity",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'model', 'label': 'Growth Model', 'type': 'select',
             'options': [
                 {'value': 'exponential', 'label': 'Exponential Growth (dN/dt = rN)'},
                 {'value': 'logistic', 'label': 'Logistic Growth (dN/dt = rN(K-N)/K)'},
             ], 'default': 'logistic'},
            {'name': 'N0', 'label': 'Initial Population (N₀)', 'type': 'range',
             'min': 10, 'max': 500, 'default': 50, 'step': 10},
            {'name': 'r', 'label': 'Intrinsic Growth Rate (r)', 'type': 'range',
             'min': 0.1, 'max': 1.5, 'default': 0.5, 'step': 0.05},
            {'name': 'K', 'label': 'Carrying Capacity (K)', 'type': 'range',
             'min': 200, 'max': 5000, 'default': 1000, 'step': 100},
            {'name': 'years', 'label': 'Simulation Time (years)', 'type': 'range',
             'min': 5, 'max': 50, 'default': 20, 'step': 5},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        model = params.get('model', 'logistic')
        N0 = float(params.get('N0', 50))
        r = float(params.get('r', 0.5))
        K = float(params.get('K', 1000))
        years = int(params.get('years', 20))

        # Simulate population
        dt = 0.1
        N = N0
        pop_data = [{'year': 0, 'N': round(N0), 'growth_rate': round(r * N0, 2)}]

        t = 0
        while t < years:
            if model == 'exponential':
                dN = r * N * dt
            else:
                dN = r * N * ((K - N) / K) * dt
            N = max(0, N + dN)
            t += dt
            if abs(t - round(t)) < dt/2:
                gr = r * N if model == 'exponential' else r * N * ((K - N) / K)
                pop_data.append({'year': round(t), 'N': round(N), 'growth_rate': round(gr, 2)})

        # Mark-recapture (Lincoln-Petersen)
        marked = 50
        total_second_catch = 200
        recaptured = round(marked * (N0 + 50) / (N0 + 100))
        estimated_N = round((marked * total_second_catch) / max(recaptured, 1))

        return {
            'success': True,
            'measurements': {
                'final_population': round(N),
                'carrying_capacity': K,
                'growth_rate_r': r,
                'population_at_inflection': round(K / 2) if model == 'logistic' else None,
                'estimated_N_mark_recapture': estimated_N,
                'doubling_time': round(math.log(2) / r, 2) if r > 0 else None,
            },
            'population_data': pop_data,
            'equation': 'dN/dt = rN' if model == 'exponential' else 'dN/dt = rN(K-N)/K',
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('final_population', 'Final Population Size', 30),
            ('doubling_time', 'Doubling Time', 30),
            ('estimated_N_mark_recapture', 'Mark-Recapture Estimate', 40),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key)
            if ev is None:
                scores[key] = max_pts; continue
            sv = float(submission.get(key, 0))
            err = abs(sv - ev) / abs(ev) if ev != 0 else 0
            if err <= 0.05: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.2: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class GeneticsExperiment:
    name = "Mendelian Genetics & Probability"
    discipline = "biology"
    experiment_type = "genetics"
    difficulty = "intermediate"
    form_level = "Form 4"
    topic = "Genetics & Inheritance"
    learning_objectives = [
        "Apply Mendel's laws to predict offspring genotypes and phenotypes",
        "Construct and interpret Punnett squares",
        "Calculate expected ratios for monohybrid and dihybrid crosses",
        "Distinguish between dominant, recessive, and codominant inheritance",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'cross_type', 'label': 'Type of Cross', 'type': 'select',
             'options': [
                 {'value': 'monohybrid', 'label': 'Monohybrid Cross (1 gene)'},
                 {'value': 'dihybrid', 'label': 'Dihybrid Cross (2 genes)'},
                 {'value': 'codominance', 'label': 'Codominance (ABO Blood Groups)'},
             ], 'default': 'monohybrid'},
            {'name': 'parent1', 'label': 'Parent 1 Genotype', 'type': 'select',
             'options': [
                 {'value': 'Tt', 'label': 'Tt (Heterozygous Tall)'},
                 {'value': 'TT', 'label': 'TT (Homozygous Tall)'},
                 {'value': 'tt', 'label': 'tt (Homozygous Short)'},
             ], 'default': 'Tt'},
            {'name': 'parent2', 'label': 'Parent 2 Genotype', 'type': 'select',
             'options': [
                 {'value': 'Tt', 'label': 'Tt (Heterozygous Tall)'},
                 {'value': 'TT', 'label': 'TT (Homozygous Tall)'},
                 {'value': 'tt', 'label': 'tt (Homozygous Short)'},
             ], 'default': 'Tt'},
            {'name': 'num_offspring', 'label': 'Number of Offspring', 'type': 'range',
             'min': 100, 'max': 2000, 'default': 1000, 'step': 100},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        cross = params.get('cross_type', 'monohybrid')
        p1 = params.get('parent1', 'Tt')
        p2 = params.get('parent2', 'Tt')
        n = int(params.get('num_offspring', 1000))

        if cross == 'monohybrid':
            # Punnett square
            gametes1 = list(p1)
            gametes2 = list(p2)
            punnett = []
            genotype_counts = {}
            for g1 in gametes1:
                for g2 in gametes2:
                    geno = ''.join(sorted([g1, g2], key=lambda x: x.lower(), reverse=True))
                    punnett.append({'g1': g1, 'g2': g2, 'offspring': geno})
                    genotype_counts[geno] = genotype_counts.get(geno, 0) + 1

            total = len(punnett)
            genotype_ratios = {k: round(v / total, 4) for k, v in genotype_counts.items()}

            # Phenotype ratios
            dominant_char = max(genotype_counts, key=lambda x: x.upper()[0] == x[0])
            dominant_count = sum(v for k, v in genotype_counts.items() if k[0].isupper())
            recessive_count = sum(v for k, v in genotype_counts.items() if k[0].islower())
            phenotype_ratio = f"{dominant_count}:{recessive_count}"

            expected_offspring = {k: round(v * n) for k, v in genotype_ratios.items()}

            return {
                'success': True,
                'measurements': {
                    'dominant_ratio': round(dominant_count / total, 4),
                    'recessive_ratio': round(recessive_count / total, 4),
                    'phenotype_ratio': phenotype_ratio,
                    'expected_tall': expected_offspring.get('TT', 0) + expected_offspring.get('Tt', 0),
                    'expected_short': expected_offspring.get('tt', 0),
                },
                'punnett_square': punnett,
                'genotype_ratios': genotype_ratios,
                'expected_offspring': expected_offspring,
                'cross': f'{p1} × {p2}',
            }

        return {'success': True, 'measurements': {}, 'punnett_square': []}

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('dominant_ratio', 'Dominant Phenotype Ratio', 30),
            ('recessive_ratio', 'Recessive Phenotype Ratio', 30),
            ('expected_tall', 'Expected Tall Offspring', 20),
            ('expected_short', 'Expected Short Offspring', 20),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0:
                scores[key] = max_pts if sv == 0 else 0; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.03: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.1: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class EnzymeActivityExperiment:
    name = "Enzyme Activity (Catalase)"
    discipline = "biology"
    experiment_type = "enzyme_activity"
    difficulty = "intermediate"
    form_level = "Form 4"
    topic = "Biochemistry — Enzymes"
    learning_objectives = [
        "Investigate the effect of pH on enzyme activity",
        "Investigate the effect of temperature on enzyme activity",
        "Explain enzyme-substrate interaction using the lock-and-key model",
        "Define and calculate Vmax and Km from enzyme kinetics",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'variable', 'label': 'Independent Variable', 'type': 'select',
             'options': [
                 {'value': 'pH', 'label': 'pH (effect on catalase)'},
                 {'value': 'temperature', 'label': 'Temperature (°C)'},
                 {'value': 'substrate_conc', 'label': 'Substrate Concentration [H₂O₂]'},
             ], 'default': 'pH'},
            {'name': 'pH', 'label': 'pH', 'type': 'range', 'min': 2, 'max': 12, 'default': 7, 'step': 0.5},
            {'name': 'temperature', 'label': 'Temperature (°C)', 'type': 'range',
             'min': 0, 'max': 80, 'default': 37, 'step': 5, 'unit': '°C'},
            {'name': 'substrate_conc', 'label': '[H₂O₂] (mol/dm³)', 'type': 'range',
             'min': 0.01, 'max': 0.5, 'default': 0.1, 'step': 0.01, 'unit': 'mol/dm³'},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        variable = params.get('variable', 'pH')
        pH = float(params.get('pH', 7))
        T = float(params.get('temperature', 37))
        S = float(params.get('substrate_conc', 0.1))

        # Catalase optimal pH ≈ 7, optimal T ≈ 37°C
        Vmax = 100
        Km = 0.05

        pH_factor = math.exp(-(pH - 7)**2 / 4)
        T_factor = math.exp(-(T - 37)**2 / 200) if T <= 50 else math.exp(-(T - 37)**2 / 50)
        v = Vmax * pH_factor * T_factor * (S / (Km + S))

        # Series data based on variable
        series_data = []
        if variable == 'pH':
            for ph in [i * 0.5 for i in range(4, 25)]:
                pf = math.exp(-(ph - 7)**2 / 4)
                tf = math.exp(-(T - 37)**2 / 200)
                rate = Vmax * pf * tf * (S / (Km + S))
                series_data.append({'x': ph, 'y': round(rate, 2), 'label': f'pH {ph}'})
        elif variable == 'temperature':
            for temp in range(0, 81, 5):
                pf = math.exp(-(pH - 7)**2 / 4)
                tf = math.exp(-(temp - 37)**2 / 200) if temp <= 50 else math.exp(-(temp - 37)**2 / 50)
                rate = Vmax * pf * tf * (S / (Km + S))
                series_data.append({'x': temp, 'y': round(rate, 2), 'label': f'{temp}°C'})
        else:
            for s_conc in [round(i * 0.02, 2) for i in range(1, 26)]:
                pf = math.exp(-(pH - 7)**2 / 4)
                tf = math.exp(-(T - 37)**2 / 200)
                rate = Vmax * pf * tf * (s_conc / (Km + s_conc))
                series_data.append({'x': s_conc, 'y': round(rate, 2), 'label': f'{s_conc} mol/dm³'})

        return {
            'success': True,
            'measurements': {
                'reaction_rate': round(v, 2),
                'Vmax': Vmax,
                'Km': Km,
                'pH_optimum': 7,
                'T_optimum': 37,
                'pH_factor': round(pH_factor, 4),
                'T_factor': round(T_factor, 4),
            },
            'series_data': series_data,
            'equation': '2H₂O₂ → 2H₂O + O₂ (catalysed by catalase)',
            'michaelis_menten': f'v = Vmax×[S]/(Km+[S]) = {Vmax}×{S}/({Km}+{S}) = {round(v,2)}',
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('reaction_rate', 'Reaction Rate', 35),
            ('pH_optimum', 'Optimal pH', 25),
            ('T_optimum', 'Optimal Temperature', 25),
            ('Km', 'Michaelis Constant Km', 15),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0:
                scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.05: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.15: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


BIOLOGY_EXPERIMENTS = {
    'osmosis': OsmosisExperiment,
    'photosynthesis': PhotosynthesisExperiment,
    'population_growth': PopulationGrowthExperiment,
    'genetics': GeneticsExperiment,
    'enzyme_activity': EnzymeActivityExperiment,
}
