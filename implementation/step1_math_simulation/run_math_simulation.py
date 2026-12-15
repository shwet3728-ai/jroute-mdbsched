#!/usr/bin/env python3
"""Step 1: laptop-friendly mathematical simulation for J-ROUTE and MDB-Sched.

- Uses discrete parameter sets (PnC / cartesian product) to test formula behavior.
- Checks constraints and feasibility.
- Saves raw CSV and summary JSON for future work.

No GPU required.
"""
from __future__ import annotations
import csv, json, math, itertools, os, datetime
from pathlib import Path

ROOT = Path('/Users/shwet/Device-A/research/energy-efficient-ai')
OUT = ROOT / 'results/step1'
OUT.mkdir(parents=True, exist_ok=True)
IMPL = ROOT / 'implementation/step1_math_simulation'
IMPL.mkdir(parents=True, exist_ok=True)

NOW = datetime.datetime.now().isoformat(timespec='seconds')

# -----------------------------
# Utility
# -----------------------------

def write_csv(path, rows, fieldnames):
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def pct(n, d):
    return 0.0 if d == 0 else (100.0 * n / d)

# -----------------------------
# J-ROUTE simulation
# -----------------------------

def simulate_jroute():
    # Model parameter sets (all values in joules/probabilities/seconds as noted)
    small = {
        'name': 'small',
        'p_correct': [0.40, 0.60, 0.80],
        'E_j': [1.0, 2.0],
        'latency_s': [0.5, 1.0],
    }
    medium = {
        'name': 'medium',
        'p_correct': [0.60, 0.80, 0.90],
        'E_j': [3.0, 5.0],
        'latency_s': [1.0, 2.0],
    }
    large = {
        'name': 'large',
        'p_correct': [0.85, 0.95, 0.99],
        'E_j': [8.0, 12.0],
        'latency_s': [2.0, 3.5],
    }
    models = [small, medium, large]

    # policy/decision parameters
    taus = [0.70, 0.80, 0.90]               # quality target
    t_tau_margins = [0.00, 0.05]            # calibration threshold margin over tau (t_tau = tau+margin, capped 1)
    verify_overhead_j = [0.05, 0.20]        # J_verify per escalation check
    accept_thresholds = [0.50, 0.70]        # cascade accepts answer if model p_correct >= this
    router_overhead_j = [0.01, 0.05]

    # Full cartesian product across model configs (PnC over value sets)
    rows = []
    combo_id = 0
    # iterate over all model parameter combinations
    for p_s in small['p_correct']:
      for e_s in small['E_j']:
        for l_s in small['latency_s']:
          for p_m in medium['p_correct']:
            for e_m in medium['E_j']:
              for l_m in medium['latency_s']:
                for p_l in large['p_correct']:
                  for e_l in large['E_j']:
                    for l_l in large['latency_s']:
                      for tau in taus:
                        for margin in t_tau_margins:
                          t_tau = min(1.0, tau + margin)
                          for vj in verify_overhead_j:
                            for acc_th in accept_thresholds:
                              for rj in router_overhead_j:
                                combo_id += 1
                                mcfg = {
                                    'small': {'p':p_s,'E':e_s,'L':l_s},
                                    'medium':{'p':p_m,'E':e_m,'L':l_m},
                                    'large': {'p':p_l,'E':e_l,'L':l_l},
                                }
                                # candidate actions: single models
                                actions = []
                                for name,c in mcfg.items():
                                    actions.append({
                                        'action': name,
                                        'type': 'single',
                                        'E_total': rj + c['E'],
                                        'P_correct': c['p'],
                                        'latency': c['L'],
                                        'path':'-'
                                    })
                                # cascades: all permutations of length 2 and 3 (PnC)
                                names = ['small','medium','large']
                                for rlen in [2,3]:
                                    for perm in itertools.permutations(names, rlen):
                                        # cascade logic: run in order, accept if p_correct >= accept_threshold
                                        # (simplified model for math check)
                                        # expected energy = sum P(reach i)*(E_i + verify if not last)
                                        reach_prob = 1.0
                                        exp_E = rj
                                        exp_lat = 0.0
                                        p_success = 0.0
                                        path_steps = []
                                        valid = True
                                        for i, nm in enumerate(perm):
                                            c = mcfg[nm]
                                            step_E = c['E'] + (vj if i < len(perm)-1 else 0.0)
                                            exp_E += reach_prob * step_E
                                            exp_lat += reach_prob * c['L']
                                            # accept if model confidence/proxy >= accept_threshold
                                            accept = c['p'] >= acc_th
                                            if accept:
                                                p_success += reach_prob * c['p']
                                                # those accepted but wrong are not success; remaining go to next only if not accepted
                                                # simplified: if accepted, stop regardless of correctness (real system would verify)
                                                reach_next = 0.0
                                            else:
                                                # not accepted -> escalate
                                                reach_next = reach_prob
                                            path_steps.append(nm)
                                            reach_prob = reach_next
                                        # if reached end without acceptance, last was used
                                        if reach_prob > 0:
                                            last = mcfg[perm[-1]]
                                            # last step already counted; success from remaining
                                            p_success += reach_prob * last['p']
                                        actions.append({
                                            'action': 'cascade:' + '>'.join(perm),
                                            'type': f'cascade_{rlen}',
                                            'E_total': exp_E,
                                            'P_correct': p_success,
                                            'latency': exp_lat,
                                            'path': '>'.join(perm)
                                        })

                                # evaluate actions
                                # baseline always-large
                                large_action = [a for a in actions if a['action']=='large'][0]
                                # J-ROUTE decision: min E_total subject to P_correct >= t_tau
                                feasible = [a for a in actions if a['P_correct'] >= t_tau]
                                if feasible:
                                    chosen = min(feasible, key=lambda x:(x['E_total'], -x['P_correct']))
                                    decision = 'feasible'
                                else:
                                    # fallback: highest P_correct then lowest energy
                                    chosen = max(actions, key=lambda x:(x['P_correct'], -x['E_total']))
                                    decision = 'fallback_no_feasible'

                                # checks
                                checks = []
                                if not (0.0 <= tau <= 1.0): checks.append('tau_out_of_range')
                                if not (0.0 <= t_tau <= 1.0): checks.append('t_tau_out_of_range')
                                if chosen['E_total'] < 0: checks.append('negative_energy')
                                if not (0.0 <= chosen['P_correct'] <= 1.0): checks.append('p_out_of_range')
                                if decision=='feasible' and chosen['P_correct'] < t_tau - 1e-9:
                                    checks.append('constraint_violation')
                                checks_str = ';'.join(checks) if checks else 'ok'

                                row = {
                                    'combo_id': combo_id,
                                    'p_small':p_s,'E_small':e_s,'L_small':l_s,
                                    'p_medium':p_m,'E_medium':e_m,'L_medium':l_m,
                                    'p_large':p_l,'E_large':e_l,'L_large':l_l,
                                    'tau':tau,'t_tau':round(t_tau,3),'verify_J':vj,'accept_th':acc_th,'router_J':rj,
                                    'decision':decision,
                                    'chosen_action':chosen['action'],
                                    'chosen_type':chosen['type'],
                                    'chosen_E_j':round(chosen['E_total'],4),
                                    'chosen_p_correct':round(chosen['P_correct'],6),
                                    'chosen_latency_s':round(chosen['latency'],4),
                                    'large_E_j':round(large_action['E_total'],4),
                                    'large_p_correct':round(large_action['P_correct'],6),
                                    'energy_saved_vs_large_j':round(large_action['E_total']-chosen['E_total'],4),
                                    'energy_saved_vs_large_pct':round(pct(large_action['E_total']-chosen['E_total'], large_action['E_total']),4),
                                    'quality_delta_vs_large':round(chosen['P_correct']-large_action['P_correct'],6),
                                    'num_feasible_actions':len(feasible),
                                    'checks':checks_str,
                                }
                                rows.append(row)

    # Save full rows
    fieldnames = list(rows[0].keys())
    write_csv(OUT / 'jroute_math_simulation.csv', rows, fieldnames)

    # Summary
    total = len(rows)
    feasible = [r for r in rows if r['decision']=='feasible']
    fallback = [r for r in rows if r['decision']!='feasible']
    violations = [r for r in rows if r['checks']!='ok']
    saved_energy = [r for r in feasible if r['energy_saved_vs_large_j'] > 0]
    same_or_better_quality = [r for r in feasible if r['quality_delta_vs_large'] >= -1e-9]

    # by chosen action type
    by_type = {}
    for r in rows:
        by_type[r['chosen_type']] = by_type.get(r['chosen_type'], 0) + 1

    summary = {
        'generated_at': NOW,
        'what': 'J-ROUTE mathematical PnC simulation',
        'parameter_sets': {
            'small': small,
            'medium': medium,
            'large': large,
            'taus': taus,
            't_tau_margins': t_tau_margins,
            'verify_overhead_j': verify_overhead_j,
            'accept_thresholds': accept_thresholds,
            'router_overhead_j': router_overhead_j,
            'cascade_lengths': [2,3],
            'cascade_order': 'all permutations (PnC) of 2 and 3 models from [small,medium,large]'
        },
        'counts': {
            'total_combinations': total,
            'feasible_decisions': len(feasible),
            'fallback_no_feasible': len(fallback),
            'constraint_or_math_violations': len(violations),
            'feasible_with_energy_saved_vs_always_large': len(saved_energy),
            'feasible_with_quality_ge_large': len(same_or_better_quality),
            'chosen_action_type_counts': by_type,
        },
        'notes': [
            'This is a mathematical/proxy simulation, not real hardware measurement.',
            'Cascade accept rule is simplified for math checking: accept when p_correct >= accept_threshold.',
            'Real system must use calibrated p_cal and measured J_total.',
            'All permutations were included intentionally (PnC) including non-sensible orders; results show which are selected/feasible.'
        ]
    }
    with open(OUT / 'jroute_math_simulation_summary.json','w') as f:
        json.dump(summary, f, indent=2)
    return summary

# -----------------------------
# MDB-Sched simulation
# -----------------------------

def simulate_mdbsched():
    # Workload/request features
    model_weights = {'M1': 2_000_000_000, 'M2': 7_000_000_000}  # bytes (2GB,7GB) representative
    reqs = []
    # request type parameter sets (PnC style over categories)
    model_ids = ['M1','M2']
    prefix_tokens = [0, 256, 1024]
    kv_needed_tokens = [256, 1024]
    output_tokens = [64, 256]
    slo_tight = [True, False]

    for model_id, pfx, kv, out_tok, tight in itertools.product(model_ids,prefix_tokens,kv_needed_tokens,output_tokens,slo_tight):
        reqs.append({'model':model_id,'prefix_tokens':pfx,'kv_tokens':kv,'out_tokens':out_tok,'slo_tight':tight})

    # GPU/placement states
    states = [
        {'name':'gpu_hot_same_model_prefix', 'model_loaded':'same', 'prefix_cached':'full', 'mem_pressure':0.1, 'base_ttft':0.2, 'base_tbt':0.02},
        {'name':'gpu_hot_same_model_noprefix', 'model_loaded':'same', 'prefix_cached':'none', 'mem_pressure':0.2, 'base_ttft':0.3, 'base_tbt':0.02},
        {'name':'gpu_warm_other_model_prefix', 'model_loaded':'other', 'prefix_cached':'full', 'mem_pressure':0.3, 'base_ttft':0.6, 'base_tbt':0.03},
        {'name':'gpu_cold_noprefix', 'model_loaded':'none', 'prefix_cached':'none', 'mem_pressure':0.1, 'base_ttft':1.2, 'base_tbt':0.03},
        {'name':'gpu_hot_but_memory_pressure', 'model_loaded':'same', 'prefix_cached':'partial', 'mem_pressure':0.9, 'base_ttft':0.4, 'base_tbt':0.04},
    ]

    # cost/physics-like proxy parameters (evidence/proxy model)
    e_hbm_j_per_byte = [1e-11, 5e-11]  # proxy range for sensitivity
    b_per_kv_token = [128, 256]        # bytes per token for KV approximation factor
    static_power_w = [50, 150]
    spill_penalty_bytes = [0, 50_000_000]
    d_ttft = {True:0.8, False:2.0}
    d_tbt = {True:0.03, False:0.08}

    rows=[]
    combo=0
    for req in reqs:
        for bkv in b_per_kv_token:
            for e_hbm in e_hbm_j_per_byte:
                for p_static in static_power_w:
                    for spill_penalty in spill_penalty_bytes:
                        combo += 1
                        candidates=[]
                        for st in states:
                            W = model_weights[req['model']]
                            cold = 1 if st['model_loaded'] != 'same' else 0
                            # prefix reuse
                            if st['prefix_cached']=='full':
                                prefix_reuse = req['prefix_tokens'] * bkv
                                kv_miss = max(0, req['kv_tokens'] - req['prefix_tokens']) * bkv
                            elif st['prefix_cached']=='partial':
                                prefix_reuse = int(0.5 * req['prefix_tokens'] * bkv)
                                kv_miss = max(0, req['kv_tokens'] - int(0.5*req['prefix_tokens'])) * bkv
                            else:
                                prefix_reuse = 0
                                kv_miss = req['kv_tokens'] * bkv

                            weight_load = (W if cold else 0)  # simplified: cold load full model
                            spill = int(spill_penalty * st['mem_pressure'])
                            deltaB = weight_load + kv_miss + spill - prefix_reuse
                            # prevent negative bytes moved (reuse cannot create negative physical transfer in this proxy)
                            bytes_moved_proxy = max(0, deltaB)

                            # latency proxy model (simple): base + penalties
                            ttft = st['base_ttft'] + (0.8 if cold else 0.0) + (0.002*req['prefix_tokens']/256) - (0.1 if st['prefix_cached']=='full' and req['prefix_tokens']>0 else 0.0)
                            tbt = st['base_tbt'] + (0.02*st['mem_pressure'])
                            # runtime proxy
                            runtime = ttft + req['out_tokens']*tbt
                            # energy proxy
                            e_compute_proxy = req['out_tokens'] * (0.002 if req['model']=='M1' else 0.004)
                            e_proxy = bytes_moved_proxy * e_hbm + p_static*runtime + e_compute_proxy

                            feasible = (ttft <= d_ttft[req['slo_tight']] and tbt <= d_tbt[req['slo_tight']])
                            candidates.append({
                                'placement': st['name'],
                                'bytes_moved_proxy': bytes_moved_proxy,
                                'deltaB_raw': deltaB,
                                'weight_load': weight_load,
                                'kv_miss': kv_miss,
                                'spill': spill,
                                'prefix_reuse': prefix_reuse,
                                'ttft_s': round(ttft,4),
                                'tbt_s': round(tbt,4),
                                'runtime_s': round(runtime,4),
                                'E_proxy_j': round(e_proxy,6),
                                'feasible_slo': feasible,
                            })

                        feasible = [c for c in candidates if c['feasible_slo']]
                        if feasible:
                            chosen = min(feasible, key=lambda x:(x['bytes_moved_proxy'], x['E_proxy_j'], x['ttft_s']))
                            decision='feasible'
                        else:
                            chosen = min(candidates, key=lambda x:(x['ttft_s'], x['bytes_moved_proxy']))
                            decision='fallback_no_feasible'

                        # baseline: no-locality/random-like bad choice approximation -> cold_noprefix if present else worst bytes
                        baseline = [c for c in candidates if c['placement']=='gpu_cold_noprefix'][0]
                        # also best-energy feasible for reference
                        best_energy = min(feasible, key=lambda x:x['E_proxy_j']) if feasible else min(candidates, key=lambda x:x['E_proxy_j'])

                        checks=[]
                        if chosen['bytes_moved_proxy'] < 0: checks.append('negative_bytes')
                        if decision=='feasible' and not chosen['feasible_slo']: checks.append('slo_violation')
                        checks = ';'.join(checks) if checks else 'ok'

                        rows.append({
                            'case_id':combo,
                            'model':req['model'],'prefix_tokens':req['prefix_tokens'],'kv_tokens':req['kv_tokens'],'out_tokens':req['out_tokens'],'slo_tight':req['slo_tight'],
                            'b_per_kv_token':bkv,'e_hbm_j_per_byte':e_hbm,'P_static_w':p_static,'spill_penalty_bytes':spill_penalty,
                            'decision':decision,
                            'chosen_placement':chosen['placement'],
                            'chosen_bytes_moved':chosen['bytes_moved_proxy'],
                            'chosen_E_proxy_j':chosen['E_proxy_j'],
                            'chosen_ttft_s':chosen['ttft_s'],
                            'chosen_tbt_s':chosen['tbt_s'],
                            'baseline_cold_bytes_moved':baseline['bytes_moved_proxy'],
                            'baseline_cold_E_proxy_j':baseline['E_proxy_j'],
                            'bytes_saved_vs_cold':baseline['bytes_moved_proxy']-chosen['bytes_moved_proxy'],
                            'bytes_saved_vs_cold_pct':round(pct(baseline['bytes_moved_proxy']-chosen['bytes_moved_proxy'], baseline['bytes_moved_proxy']),4),
                            'energy_saved_vs_cold_j':round(baseline['E_proxy_j']-chosen['E_proxy_j'],6),
                            'energy_saved_vs_cold_pct':round(pct(baseline['E_proxy_j']-chosen['E_proxy_j'], baseline['E_proxy_j']),4),
                            'best_energy_feasible_placement':best_energy['placement'],
                            'best_energy_feasible_E_proxy_j':best_energy['E_proxy_j'],
                            'chosen_is_best_energy_feasible': chosen['placement']==best_energy['placement'],
                            'num_feasible':len(feasible),
                            'checks':checks,
                        })

    fieldnames=list(rows[0].keys())
    write_csv(OUT / 'mdbsched_math_simulation.csv', rows, fieldnames)

    total=len(rows)
    feasible=[r for r in rows if r['decision']=='feasible']
    violations=[r for r in rows if r['checks']!='ok']
    bytes_saved=[r for r in feasible if r['bytes_saved_vs_cold']>0]
    energy_saved=[r for r in feasible if r['energy_saved_vs_cold_j']>0]
    chosen_matches_best_energy=[r for r in feasible if r['chosen_is_best_energy_feasible']]

    by_place={}
    for r in rows:
        by_place[r['chosen_placement']] = by_place.get(r['chosen_placement'],0)+1

    summary={
        'generated_at':NOW,
        'what':'MDB-Sched mathematical/proxy PnC simulation',
        'parameter_sets':{
            'model_weights_bytes':model_weights,
            'request_grid':{'model_ids':model_ids,'prefix_tokens':prefix_tokens,'kv_needed_tokens':kv_needed_tokens,'output_tokens':output_tokens,'slo_tight':[True,False]},
            'placement_states':[s['name'] for s in states],
            'b_per_kv_token':b_per_kv_token,
            'e_hbm_j_per_byte':e_hbm_j_per_byte,
            'static_power_w':static_power_w,
            'spill_penalty_bytes':spill_penalty_bytes,
        },
        'counts':{
            'total_cases':total,
            'feasible_cases':len(feasible),
            'fallback_no_feasible':total-len(feasible),
            'violations':len(violations),
            'feasible_with_bytes_saved_vs_cold':len(bytes_saved),
            'feasible_with_proxy_energy_saved_vs_cold':len(energy_saved),
            'feasible_where_min_bytes_also_min_energy':len(chosen_matches_best_energy),
            'chosen_placement_counts':by_place,
        },
        'notes':[
            'Proxy model only (not measured hardware counters).',
            'Shows when bytes-minimization aligns with energy proxy and when it does not (runtime/static power can dominate).',
            'Used to validate formula structure and decision logic on laptop without GPU.'
        ]
    }
    with open(OUT / 'mdbsched_math_simulation_summary.json','w') as f:
        json.dump(summary,f,indent=2)
    return summary


def main():
    j = simulate_jroute()
    m = simulate_mdbsched()
    report = {
        'generated_at': NOW,
        'step': 'Step 1 - mathematical simulation (laptop-friendly)',
        'location': str(OUT),
        'jroute_summary_file': 'jroute_math_simulation_summary.json',
        'mdbsched_summary_file': 'mdbsched_math_simulation_summary.json',
        'jroute_counts': j['counts'],
        'mdbsched_counts': m['counts'],
    }
    with open(OUT / 'step1_summary.json','w') as f:
        json.dump(report,f,indent=2)
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
