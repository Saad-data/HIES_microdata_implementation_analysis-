"""Partial reimbursement and the two common removed-spending budgets.

The share of eligible spending removed under budget B is min(1, B / C).
C is the amount full removal of that benefit would take off the household
file. Spending actually removed, and the part of B that eligible spending
cannot absorb, are reported separately. A benefit that runs out of eligible
spending below B is not an equal-spend comparison.

The primary paired bootstrap holds B at the full-sample costs of S1 and of
S6. A sensitivity recomputes those two costs inside each replicate. The two
answer different questions, and both are reported.
"""

import numpy as np

import oope_config as C


def reimbursement(budget, eligible):
    budget = float(budget)
    eligible = float(eligible)
    if eligible <= 0:
        return {
            "r": 0.0,
            "removed": 0.0,
            "unused": budget,
            "equal_spend": False,
            "reason": "no_eligible_spending",
        }
    share = min(1.0, budget / eligible)
    removed = share * eligible
    unused = budget - removed
    equal = unused <= 1e-6 * max(1.0, budget)
    return {
        "r": share,
        "removed": removed,
        "unused": unused,
        "equal_spend": equal,
        "reason": "full_budget" if equal else "eligible_spending_exhausted",
    }


def reference_budgets(full_sample_costs, mode):
    """full_sample_costs maps a scenario code to its full-removal total.

    mode 'fixed' uses these amounts in every replicate.
    mode 'recalculated' is the same function applied to the replicate's own costs.
    """
    if mode not in (C.BUDGET_PRIMARY, C.BUDGET_SENSITIVITY):
        raise ValueError("mode must be 'fixed' or 'recalculated'.")
    if "S1" not in full_sample_costs or "S6" not in full_sample_costs:
        raise ValueError("Budgets are the full-removal costs of S1 and S6.")
    return {
        "mode": mode,
        "B_S1": float(full_sample_costs["S1"]),
        "B_S6": float(full_sample_costs["S6"]),
    }


def apply_share(health, eligible, share):
    """Remove a share of eligible spending. Consumption is not an argument.

    The returned health bill is what remains. A share of 1 removes all
    eligible spending. A share of 0 removes none.
    """
    health = np.asarray(health, dtype=float)
    eligible = np.asarray(eligible, dtype=float)
    share = float(share)
    if share < 0 or share > 1:
        raise ValueError("The reimbursement share is between 0 and 1.")
    removed = share * eligible
    return health - removed, removed


def is_catastrophic(health, consumption, line=0.10):
    health = np.asarray(health, dtype=float)
    consumption = np.asarray(consumption, dtype=float)
    return health / consumption > line


def benefit_label(che_before, che_after):
    """1 when a household is over the line before full S1 and not after it.

    The label is a property of the static simulation. It is not an effect of
    a programme that was implemented.
    """
    before = np.asarray(che_before).astype(bool)
    after = np.asarray(che_after).astype(bool)
    return (before & ~after).astype(int)


def paired_rank(difference):
    """Share of replicates in which the first scenario exceeds the second."""
    difference = np.asarray(difference, dtype=float)
    return {
        "mean_difference": float(np.mean(difference)),
        "share_first_higher": float(np.mean(difference > 0)),
        "share_second_higher": float(np.mean(difference < 0)),
    }
