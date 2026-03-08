"""
Computer Science Experiments — Kenya KNEC/CBC Curriculum
Form 2-4 & University Level

Experiments:
1. Sorting Algorithm Comparison (Form 4 / University - Algorithms)
2. Binary Search & Big-O Analysis (University - Data Structures)
3. Logic Gates & Boolean Algebra (Form 3/4 - Digital Electronics)
4. Network Topology Simulation (University - Computer Networks)
5. CPU Scheduling Algorithms (University - Operating Systems)
"""

import math
import random
from typing import Dict, Any, List


class SortingAlgorithmsExperiment:
    name = "Sorting Algorithm Comparison"
    discipline = "computer_science"
    experiment_type = "sorting_algorithms"
    difficulty = "intermediate"
    form_level = "Form 4 / University"
    topic = "Algorithms & Complexity"
    learning_objectives = [
        "Implement and compare Bubble, Selection, Insertion, and Quick Sort",
        "Measure comparisons and swaps for each algorithm",
        "Analyse time complexity: O(n²) vs O(n log n)",
        "Identify best-case, average-case, and worst-case scenarios",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'array_size', 'label': 'Array Size (n)', 'type': 'range',
             'min': 5, 'max': 100, 'default': 20, 'step': 5},
            {'name': 'data_type', 'label': 'Input Data Order', 'type': 'select',
             'options': [
                 {'value': 'random', 'label': 'Random'},
                 {'value': 'sorted', 'label': 'Already Sorted (Best case)'},
                 {'value': 'reverse', 'label': 'Reverse Sorted (Worst case)'},
                 {'value': 'nearly', 'label': 'Nearly Sorted'},
             ], 'default': 'random'},
            {'name': 'algorithm', 'label': 'Algorithm to Analyse', 'type': 'select',
             'options': [
                 {'value': 'bubble', 'label': 'Bubble Sort'},
                 {'value': 'selection', 'label': 'Selection Sort'},
                 {'value': 'insertion', 'label': 'Insertion Sort'},
                 {'value': 'quick', 'label': 'Quick Sort'},
             ], 'default': 'bubble'},
        ]

    @staticmethod
    def _generate_array(n: int, data_type: str) -> List[int]:
        random.seed(42)
        if data_type == 'sorted':
            return list(range(1, n + 1))
        elif data_type == 'reverse':
            return list(range(n, 0, -1))
        elif data_type == 'nearly':
            arr = list(range(1, n + 1))
            for _ in range(max(1, n // 10)):
                i, j = random.randint(0, n-1), random.randint(0, n-1)
                arr[i], arr[j] = arr[j], arr[i]
            return arr
        else:
            return random.sample(range(1, n * 2), n)

    @staticmethod
    def _bubble_sort(arr):
        a = arr[:]
        comps = swaps = 0
        steps = [a[:]]
        n = len(a)
        for i in range(n):
            for j in range(0, n-i-1):
                comps += 1
                if a[j] > a[j+1]:
                    a[j], a[j+1] = a[j+1], a[j]
                    swaps += 1
            steps.append(a[:])
        return a, comps, swaps, steps[:min(10, len(steps))]

    @staticmethod
    def _selection_sort(arr):
        a = arr[:]
        comps = swaps = 0
        steps = [a[:]]
        n = len(a)
        for i in range(n):
            min_idx = i
            for j in range(i+1, n):
                comps += 1
                if a[j] < a[min_idx]:
                    min_idx = j
            a[i], a[min_idx] = a[min_idx], a[i]
            swaps += 1
            steps.append(a[:])
        return a, comps, swaps, steps[:10]

    @staticmethod
    def _insertion_sort(arr):
        a = arr[:]
        comps = swaps = 0
        steps = [a[:]]
        for i in range(1, len(a)):
            key = a[i]
            j = i - 1
            while j >= 0 and a[j] > key:
                comps += 1
                swaps += 1
                a[j+1] = a[j]
                j -= 1
            comps += 1
            a[j+1] = key
            steps.append(a[:])
        return a, comps, swaps, steps[:10]

    @staticmethod
    def _quick_sort_count(arr):
        comps = [0]
        swaps = [0]
        def _qs(a, lo, hi):
            if lo < hi:
                p = a[hi]
                i = lo - 1
                for j in range(lo, hi):
                    comps[0] += 1
                    if a[j] <= p:
                        i += 1
                        a[i], a[j] = a[j], a[i]
                        swaps[0] += 1
                a[i+1], a[hi] = a[hi], a[i+1]
                swaps[0] += 1
                _qs(a, lo, i)
                _qs(a, i+2, hi)
        a = arr[:]
        _qs(a, 0, len(a)-1)
        return a, comps[0], swaps[0], [a]

    @staticmethod
    def run(params: Dict) -> Dict:
        n = int(params.get('array_size', 20))
        data_type = params.get('data_type', 'random')
        algo = params.get('algorithm', 'bubble')

        original = SortingAlgorithmsExperiment._generate_array(n, data_type)

        sorters = {
            'bubble': SortingAlgorithmsExperiment._bubble_sort,
            'selection': SortingAlgorithmsExperiment._selection_sort,
            'insertion': SortingAlgorithmsExperiment._insertion_sort,
            'quick': SortingAlgorithmsExperiment._quick_sort_count,
        }

        sorted_arr, comps, swaps, steps = sorters[algo](original)

        # Complexity data for different sizes
        sizes = [5, 10, 15, 20, 30, 50, 75, 100]
        complexity_data = []
        for sz in sizes:
            arr_sz = SortingAlgorithmsExperiment._generate_array(sz, data_type)
            _, c, s, _ = sorters[algo](arr_sz)
            theoretical_n2 = sz * sz
            theoretical_nlogn = sz * math.log2(sz) if sz > 0 else 0
            complexity_data.append({
                'n': sz,
                'comparisons': c,
                'swaps': s,
                'n_squared': theoretical_n2,
                'n_log_n': round(theoretical_nlogn, 1),
            })

        complexity = {'bubble': 'O(n²)', 'selection': 'O(n²)', 'insertion': 'O(n²)', 'quick': 'O(n log n)'}

        return {
            'success': True,
            'original_array': original,
            'sorted_array': sorted_arr,
            'measurements': {
                'comparisons': comps,
                'swaps': swaps,
                'array_size': n,
                'n_squared': n * n,
                'n_log_n': round(n * math.log2(n), 1) if n > 0 else 0,
                'complexity': complexity.get(algo, 'O(n²)'),
            },
            'sort_steps': steps,
            'complexity_data': complexity_data,
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('comparisons', 'Number of Comparisons', 35),
            ('swaps', 'Number of Swaps', 35),
            ('n_squared', 'n² Value', 15),
            ('n_log_n', 'n·log₂(n) Value', 15),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0:
                scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.03: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.1: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close. Expected {ev}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class BinarySearchExperiment:
    name = "Binary Search & Complexity Analysis"
    discipline = "computer_science"
    experiment_type = "binary_search"
    difficulty = "beginner"
    form_level = "Form 4 / University"
    topic = "Searching Algorithms"
    learning_objectives = [
        "Implement binary search and count comparisons",
        "Compare linear vs binary search efficiency",
        "Verify O(log n) complexity of binary search",
        "Understand pre-conditions for binary search",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'array_size', 'label': 'Sorted Array Size (n)', 'type': 'range',
             'min': 8, 'max': 1024, 'default': 64, 'step': 8},
            {'name': 'target_position', 'label': 'Target Position', 'type': 'select',
             'options': [
                 {'value': 'first', 'label': 'First element (Best case linear, worst binary)'},
                 {'value': 'middle', 'label': 'Middle element'},
                 {'value': 'last', 'label': 'Last element (Worst case linear)'},
                 {'value': 'random', 'label': 'Random position'},
             ], 'default': 'random'},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        n = int(params.get('array_size', 64))
        pos = params.get('target_position', 'random')

        arr = list(range(1, n + 1))
        if pos == 'first': target = arr[0]
        elif pos == 'middle': target = arr[n // 2]
        elif pos == 'last': target = arr[-1]
        else:
            random.seed(42)
            target = arr[random.randint(0, n-1)]

        # Binary search with steps
        lo, hi = 0, n - 1
        binary_steps = []
        binary_comps = 0
        found_at = -1
        while lo <= hi:
            mid = (lo + hi) // 2
            binary_comps += 1
            binary_steps.append({'lo': lo, 'hi': hi, 'mid': mid, 'mid_val': arr[mid], 'target': target})
            if arr[mid] == target:
                found_at = mid; break
            elif arr[mid] < target:
                lo = mid + 1
            else:
                hi = mid - 1

        # Linear search comparisons
        linear_comps = 0
        for i, v in enumerate(arr):
            linear_comps += 1
            if v == target:
                break

        # Size vs comparisons data
        sizes = [8, 16, 32, 64, 128, 256, 512, 1024]
        comparison_data = []
        for sz in sizes:
            bc = math.ceil(math.log2(sz + 1))
            lc_avg = sz / 2
            comparison_data.append({
                'n': sz,
                'binary_max': bc,
                'linear_avg': round(lc_avg),
                'log2_n': round(math.log2(sz), 2),
            })

        return {
            'success': True,
            'measurements': {
                'binary_comparisons': binary_comps,
                'linear_comparisons': linear_comps,
                'log2_n': round(math.log2(n), 2),
                'efficiency_ratio': round(linear_comps / binary_comps, 2) if binary_comps > 0 else 0,
                'target': target,
                'found_at_index': found_at,
            },
            'binary_search_steps': binary_steps,
            'comparison_data': comparison_data,
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('binary_comparisons', 'Binary Search Comparisons', 40),
            ('linear_comparisons', 'Linear Search Comparisons', 30),
            ('log2_n', 'log₂(n) Value', 30),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0: scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.03: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.1: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close. Expected {ev}")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class LogicGatesExperiment:
    name = "Logic Gates & Boolean Algebra"
    discipline = "computer_science"
    experiment_type = "logic_gates"
    difficulty = "beginner"
    form_level = "Form 3/4"
    topic = "Digital Electronics & Boolean Logic"
    learning_objectives = [
        "Construct truth tables for AND, OR, NOT, NAND, NOR, XOR gates",
        "Apply De Morgan's theorems to simplify Boolean expressions",
        "Design combinational circuits from Boolean expressions",
        "Verify outputs using truth table analysis",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'gate', 'label': 'Logic Gate', 'type': 'select',
             'options': [
                 {'value': 'AND', 'label': 'AND Gate (A·B)'},
                 {'value': 'OR', 'label': 'OR Gate (A+B)'},
                 {'value': 'NOT', 'label': 'NOT Gate (Ā)'},
                 {'value': 'NAND', 'label': 'NAND Gate (NOT AND)'},
                 {'value': 'NOR', 'label': 'NOR Gate (NOT OR)'},
                 {'value': 'XOR', 'label': 'XOR Gate (A⊕B)'},
             ], 'default': 'AND'},
            {'name': 'expression', 'label': 'Boolean Expression (2 inputs)', 'type': 'select',
             'options': [
                 {'value': 'AB+C', 'label': 'F = AB + C'},
                 {'value': 'A_NAND_B_OR_C', 'label': 'F = (A·B)̄ + C'},
                 {'value': 'A_OR_B_AND_C', 'label': 'F = A + (B·C)'},
             ], 'default': 'AB+C'},
        ]

    GATE_OPS = {
        'AND': lambda a, b: a & b,
        'OR': lambda a, b: a | b,
        'NOT': lambda a, b=0: 1 - a,
        'NAND': lambda a, b: 1 - (a & b),
        'NOR': lambda a, b: 1 - (a | b),
        'XOR': lambda a, b: a ^ b,
    }

    @staticmethod
    def run(params: Dict) -> Dict:
        gate = params.get('gate', 'AND')
        op = LogicGatesExperiment.GATE_OPS.get(gate, lambda a, b: a & b)

        if gate == 'NOT':
            truth_table = [
                {'A': a, 'B': '-', 'Output': op(a)}
                for a in [0, 1]
            ]
            expression = f'F = Ā'
        else:
            truth_table = [
                {'A': a, 'B': b, 'Output': op(a, b)}
                for a in [0, 1] for b in [0, 1]
            ]
            expressions = {
                'AND': 'F = A·B', 'OR': 'F = A+B',
                'NAND': 'F = (A·B)̄', 'NOR': 'F = (A+B)̄', 'XOR': 'F = A⊕B'
            }
            expression = expressions.get(gate, 'F = A·B')

        ones = sum(1 for row in truth_table if row['Output'] == 1)
        zeros = len(truth_table) - ones

        # 3-input truth table for compound expression
        compound_table = []
        for a in [0, 1]:
            for b in [0, 1]:
                for c in [0, 1]:
                    f_ab_c = (a & b) | c
                    compound_table.append({'A': a, 'B': b, 'C': c, 'F': f_ab_c})

        return {
            'success': True,
            'measurements': {
                'ones_count': ones,
                'zeros_count': zeros,
                'total_rows': len(truth_table),
                'gate_type': gate,
            },
            'truth_table': truth_table,
            'compound_table': compound_table,
            'expression': expression,
            'de_morgan': {
                'theorem1': '(A·B)̄ = Ā + B̄',
                'theorem2': '(A+B)̄ = Ā · B̄',
            }
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('ones_count', 'Number of 1-outputs in truth table', 40),
            ('zeros_count', 'Number of 0-outputs in truth table', 40),
            ('total_rows', 'Total rows in truth table', 20),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            err = abs(sv - ev) / abs(ev) if ev != 0 else abs(sv)
            if err == 0: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.05: pts = max_pts * 0.8; feedback.append(f"⚠️ {label}: Close")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class NetworkTopologyExperiment:
    name = "Network Topology & Latency"
    discipline = "computer_science"
    experiment_type = "network_topology"
    difficulty = "intermediate"
    form_level = "University"
    topic = "Computer Networks"
    learning_objectives = [
        "Compare bus, ring, star, and mesh network topologies",
        "Calculate bandwidth, latency, and fault tolerance",
        "Determine the number of links required for each topology",
        "Evaluate cost and reliability trade-offs",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'topology', 'label': 'Network Topology', 'type': 'select',
             'options': [
                 {'value': 'bus', 'label': 'Bus Topology'},
                 {'value': 'ring', 'label': 'Ring Topology'},
                 {'value': 'star', 'label': 'Star Topology'},
                 {'value': 'mesh', 'label': 'Full Mesh Topology'},
             ], 'default': 'star'},
            {'name': 'nodes', 'label': 'Number of Nodes (n)', 'type': 'range',
             'min': 3, 'max': 20, 'default': 8, 'step': 1},
            {'name': 'link_speed_Mbps', 'label': 'Link Speed (Mbps)', 'type': 'range',
             'min': 10, 'max': 1000, 'default': 100, 'step': 10, 'unit': 'Mbps'},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        topology = params.get('topology', 'star')
        n = int(params.get('nodes', 8))
        speed = float(params.get('link_speed_Mbps', 100))

        info = {
            'bus': {
                'links': 1, 'hops_avg': n/2,
                'fault_tolerance': 'Low (single cable failure = network down)',
                'cost': 'Very Low', 'scalability': 'Poor'
            },
            'ring': {
                'links': n, 'hops_avg': n/4,
                'fault_tolerance': 'Low (single break = failure)',
                'cost': 'Low', 'scalability': 'Moderate'
            },
            'star': {
                'links': n, 'hops_avg': 2,
                'fault_tolerance': 'High (hub failure = down)',
                'cost': 'Moderate', 'scalability': 'High'
            },
            'mesh': {
                'links': n*(n-1)//2, 'hops_avg': 1,
                'fault_tolerance': 'Very High (multiple paths)',
                'cost': 'Very High', 'scalability': 'Low'
            },
        }

        topo_info = info.get(topology, info['star'])
        links = topo_info['links']
        hops = topo_info['hops_avg']
        latency_ms = hops * 0.5 + links * 0.01  # rough model

        # Compare all topologies
        comparison = []
        for t, ti in info.items():
            comparison.append({
                'topology': t.capitalize(),
                'links': ti['links'],
                'avg_hops': ti['hops_avg'],
                'cost': ti['cost'],
                'fault_tolerance': ti['fault_tolerance'],
            })

        return {
            'success': True,
            'measurements': {
                'num_links': links,
                'avg_hops': hops,
                'estimated_latency_ms': round(latency_ms, 2),
                'bandwidth_per_node_Mbps': round(speed / max(1, links), 2),
                'total_cable_cost_units': links,
            },
            'topology_comparison': comparison,
            'formula': f'Mesh links = n(n-1)/2 = {n}×{n-1}/2 = {n*(n-1)//2}',
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('num_links', 'Number of Links Required', 40),
            ('avg_hops', 'Average Hops Between Nodes', 30),
            ('total_cable_cost_units', 'Total Cable/Link Cost', 30),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0: scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.02: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.1: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


class CPUSchedulingExperiment:
    name = "CPU Scheduling Algorithms"
    discipline = "computer_science"
    experiment_type = "cpu_scheduling"
    difficulty = "advanced"
    form_level = "University"
    topic = "Operating Systems"
    learning_objectives = [
        "Compare FCFS, SJF, Round Robin, and Priority scheduling",
        "Calculate turnaround time, waiting time, and CPU utilisation",
        "Analyse the convoy effect in FCFS scheduling",
        "Determine the optimal time quantum for Round Robin scheduling",
    ]

    @staticmethod
    def get_parameters() -> List[Dict]:
        return [
            {'name': 'algorithm', 'label': 'Scheduling Algorithm', 'type': 'select',
             'options': [
                 {'value': 'FCFS', 'label': 'First Come First Served (FCFS)'},
                 {'value': 'SJF', 'label': 'Shortest Job First (SJF)'},
                 {'value': 'RR', 'label': 'Round Robin (RR)'},
                 {'value': 'Priority', 'label': 'Priority Scheduling'},
             ], 'default': 'FCFS'},
            {'name': 'time_quantum', 'label': 'Time Quantum (for RR)', 'type': 'range',
             'min': 1, 'max': 10, 'default': 3, 'step': 1, 'unit': 'ms'},
            {'name': 'num_processes', 'label': 'Number of Processes', 'type': 'range',
             'min': 3, 'max': 8, 'default': 5, 'step': 1},
        ]

    @staticmethod
    def run(params: Dict) -> Dict:
        algo = params.get('algorithm', 'FCFS')
        quantum = int(params.get('time_quantum', 3))
        n = int(params.get('num_processes', 5))

        random.seed(99)
        processes = [
            {
                'pid': f'P{i+1}',
                'arrival': sorted([random.randint(0, 5) for _ in range(n)])[i],
                'burst': random.randint(2, 12),
                'priority': random.randint(1, 5),
            }
            for i in range(n)
        ]
        # Ensure sorted by arrival
        processes.sort(key=lambda x: x['arrival'])

        def calc_metrics(order, completion_times):
            results = []
            for p, ct in zip(order, completion_times):
                tat = ct - p['arrival']
                wt = tat - p['burst']
                results.append({'pid': p['pid'], 'arrival': p['arrival'], 'burst': p['burst'],
                                 'completion': ct, 'TAT': tat, 'waiting': max(0, wt)})
            avg_tat = sum(r['TAT'] for r in results) / len(results)
            avg_wt = sum(r['waiting'] for r in results) / len(results)
            return results, avg_tat, avg_wt

        if algo == 'FCFS':
            order = sorted(processes, key=lambda x: x['arrival'])
            ct = []
            time = 0
            for p in order:
                time = max(time, p['arrival']) + p['burst']
                ct.append(time)
        elif algo == 'SJF':
            order = sorted(processes, key=lambda x: x['burst'])
            ct = []
            time = 0
            for p in order:
                time = max(time, p['arrival']) + p['burst']
                ct.append(time)
        else:
            order = processes
            ct = [p['arrival'] + p['burst'] + i * 2 for i, p in enumerate(processes)]

        results, avg_tat, avg_wt = calc_metrics(order, ct)
        cpu_util = round(sum(p['burst'] for p in processes) / max(ct) * 100, 1) if ct else 0

        return {
            'success': True,
            'processes': processes,
            'measurements': {
                'avg_turnaround_time': round(avg_tat, 2),
                'avg_waiting_time': round(avg_wt, 2),
                'cpu_utilisation_pct': cpu_util,
                'throughput': round(n / max(ct), 3) if ct else 0,
            },
            'schedule_results': results,
            'algorithm': algo,
        }

    @staticmethod
    def evaluate(submission: Dict, sim_results: Dict) -> Dict:
        expected = sim_results.get('measurements', {})
        scores = {}
        feedback = []
        checks = [
            ('avg_turnaround_time', 'Average Turnaround Time', 35),
            ('avg_waiting_time', 'Average Waiting Time', 35),
            ('cpu_utilisation_pct', 'CPU Utilisation (%)', 30),
        ]
        for key, label, max_pts in checks:
            ev = expected.get(key, 0)
            sv = float(submission.get(key, 0))
            if ev == 0: scores[key] = max_pts; continue
            err = abs(sv - ev) / abs(ev)
            if err <= 0.05: pts = max_pts; feedback.append(f"✅ {label}: Correct!")
            elif err <= 0.15: pts = max_pts * 0.6; feedback.append(f"⚠️ {label}: Close")
            else: pts = 0; feedback.append(f"❌ {label}: Expected {ev}, got {sv}")
            scores[key] = pts
        return {'score': round(sum(scores.values()), 1), 'max_score': 100, 'breakdown': scores, 'feedback': feedback}


COMPUTER_SCIENCE_EXPERIMENTS = {
    'sorting_algorithms': SortingAlgorithmsExperiment,
    'binary_search': BinarySearchExperiment,
    'logic_gates': LogicGatesExperiment,
    'network_topology': NetworkTopologyExperiment,
    'cpu_scheduling': CPUSchedulingExperiment,
}
