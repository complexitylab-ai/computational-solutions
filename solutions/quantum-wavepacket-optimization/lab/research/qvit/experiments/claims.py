"""Quantitative claims of the two README pages, rebuilt from the recomputed values.

The checker looks for the listed headers, rows and sentence fragments on each page.
Register new numerical claims here when editing the pages.
"""


def claims(v, sg):
    r = lambda x, nd=0: f"{x:.{nd}f}"
    neg = lambda x, nd=2: f"{-x:.{nd}f}"           # magnitude of a negative value written as "trailed by ..."
    return {
        "README.md": [
            "| Dimensions | Evaluation limit | QVIT-H9 | IPOP-CMA-ES | Gain, percentage points [95% CI] |",
            f"on {v['n_instances']} held-out instances per function ({v['first_instance']}–{v['last_instance']}), "
            f"never used during development. Two runs per instance, two dimensions and two algorithms gave {v['n_blind']:,} runs.",
            f"| 5 | 50,000 | {r(v['mean_h9_d5'], 2)}% | {r(v['mean_ipop_d5'], 2)}% | **{sg(v['gain_d5'])}** [{sg(v['ci_lo_d5'])}, {sg(v['ci_hi_d5'])}] |",
            f"| 20 | 200,000 | {r(v['mean_h9_d20'], 2)}% | {r(v['mean_ipop_d20'], 2)}% | **{sg(v['gain_d20'])}** [{sg(v['ci_lo_d20'])}, {sg(v['ci_hi_d20'])}] |",
            f"IPOP-CMA-ES is faster at first: in 20 dimensions it led {r(v['at20k_ipop_d20'], 1)}% to {r(v['at20k_h9_d20'], 1)}% after 20,000 evaluations",
            f"QVIT-H9 moves ahead after about {v['cross_d5_round']:,} evaluations in 5 dimensions and about {v['cross_d20_round']:,} "
            f"in 20 dimensions — {r(v['cross_pct_d5'])}% and {r(v['cross_pct_d20'])}% of the budget",
            f"Across the remaining 22 functions, the mean difference was {sg(v['rest22_d5'])} percentage points in 5 dimensions "
            f"and {sg(v['rest22_d20'])} in 20 dimensions.",
            f"On 20-dimensional Rastrigin (f3), QVIT-H9 reached {r(v['f3_h9_d20'])}% of targets versus {r(v['f3_ipop_d20'])}% for "
            f"IPOP-CMA-ES; on Büche–Rastrigin (f4), {r(v['f4_h9_d20'])}% versus {r(v['f4_ipop_d20'])}%.",
            f"(f21) in 20 dimensions, QVIT-H9 reached {r(v['f21_h9_d20'])}% versus {r(v['f21_ipop_d20'])}%.",
            f"each lowered the score by about {r((-v['abl_rank_f21_d20'] - v['abl_chirp_f21_d20']) / 2)} points",
            f"QVIT-H9 needed {r(v['speed_min'], 1)}–{r(v['speed_max'], 1)} times more evaluations",
            f"QVIT-H9 trailed by {neg(v['g4_d5'])} percentage points in 5 dimensions and {neg(v['g4_d20'])} in 20.",
        ],
        "lab/research/qvit/README.md": [
            "| QVIT-H9 minus IPOP-CMA-ES | 5 dimensions | 20 dimensions |",
            "| Required mean gain (pre-set) | > 0 | ≥ 2 |",
            "| Required minimum in every group (pre-set) | ≥ −2 | ≥ −2 |",
            f"The {v['n_abl']:,} runs cover f21 and f22, two dimensions, the full algorithm, four variants and IPOP-CMA-ES.",
            f"| Mean difference, percentage points | {sg(v['gain_d5'])} | {sg(v['gain_d20'])} |",
            f"| Paired 95% bootstrap interval | {sg(v['ci_lo_d5'])} to {sg(v['ci_hi_d5'])} | {sg(v['ci_lo_d20'])} to {sg(v['ci_hi_d20'])} |",
            f"| Worst group difference | {sg(v['worst_d5'])} | {sg(v['worst_d20'])} |",
            f"The interval for that group was {sg(v['g4_lo_d5'])} to {sg(v['g4_hi_d5'])} points in 5 dimensions and "
            f"{sg(v['g4_lo_d20'])} to {sg(v['g4_hi_d20'])} points in 20 dimensions.",
            f"QVIT-H9 overtakes IPOP-CMA-ES after {v['cross_d5']:,} evaluations in 5 dimensions and {v['cross_d20']:,} in 20 dimensions "
            f"({r(v['cross_pct_d5'])}% and {r(v['cross_pct_d20'])}% of the budget)",
            f"({r(v['auc_h9_d5'], 3)} vs {r(v['auc_ipop_d5'], 3)} in 5 dimensions, {r(v['auc_h9_d20'], 3)} vs {r(v['auc_ipop_d20'], 3)} in 20)",
            f"H9 needed {r(v['speed_min'], 2)}–{r(v['speed_max'], 2)} times as many evaluations",
            f"the mean difference over the remaining 22 functions was {sg(v['rest22_d5'])} percentage points in 5 dimensions "
            f"(95% interval {sg(v['rest22_lo_d5'])} to {sg(v['rest22_hi_d5'])}) and {sg(v['rest22_d20'])} in 20 dimensions "
            f"({sg(v['rest22_lo_d20'])} to {sg(v['rest22_hi_d20'])})",
            f"H9 reached {r(v['abl_v0_f21_d20'], 1)}% of targets against {r(v['abl_ipop_f21_d20'], 1)}% for IPOP-CMA-ES.",
            f"Without the excitations, the number of targets reached was the same in {'all 20' if v['f21_noexc_same_count'] == 20 else v['f21_noexc_same_count']} instances, "
            f"although the evaluation counts at which targets were reached differed in {'all 20' if v['f21_noexc_identical'] == 0 else 20 - v['f21_noexc_identical']}.",
            f"lowered the score by {neg(v['abl_rank_f21_d20'], 1)} points, and removing the Heller chirp by {neg(v['abl_chirp_f21_d20'], 1)} points.",
            f"Without the median-stagnation restart, all {v['f21_nomedian_identical'] + v['f22_nomedian_identical']} runs of the four cells were identical",
            f"removing the excitations lowered the score by {neg(v['abl_exc_f22_d5'], 1)} points (95% interval {sg(v['abl_exc_lo_f22_d5'], 1)} to {sg(v['abl_exc_hi_f22_d5'], 1)}).",
            f"only removing the excitations removed at least half of the summed H9 lead over IPOP-CMA-ES ({r(v['abl_share_V4_noexc'])}%); "
            f"rank weighting removed {r(v['abl_share_V1_rank'])}% and removing the chirp {r(v['abl_share_V2_nochirp'])}%.",
        ],
    }
