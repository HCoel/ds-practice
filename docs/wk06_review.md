| what | why it matters | how to fix | pyramid layer |

weakness 1:
| a = np.random.binomial(1, 0.05, m), b = np.random.binomial(1, 0.055, m) | A/A test - rates must be identical | input a check when a and b are made, to ensure rates are always equal with the other ( one base_rate used for both arms) | Layer 1 (design): if the function only takes one rate, the mistake cannot be made |

weakness 2:
| New random users are drawn at every peek, each peek is a separate experiment. | Real peeks look at the same growing data. | draw all n users once, then test the first m at each peek | Layer 3 (tests)L with this bug, 10 peeks gives about 40% instead of about 19% |

weakness 3:
| want the 'share of experiments that ever alaramed' | Adds 1 for every significant peek, so one experiment can count up to 10 times, and the result can go above 1. | one True/False per experiment (stop at the first alarm, or use any()), then average. | Layer 3: A test asserting 0 </ result </ 1 |


initial code:
import numpy as np
from scipy import stats

def peek_sim(n_sims=1000, n=5000, peeks=10):
    np.random.seed(42)
    alarms = 0
    for s in range(n_sims):
        for k in range(1, peeks + 1):
            m = n * k // peeks
            a = np.random.binomial(1, 0.05, m)
            b = np.random.binomial(1, 0.055, m)
            p = stats.ttest_ind(a, b).pvalue
            if p < 0.05:
                alarms += 1
    return alarms / n_sims


revised code:
import numpy as np
from scipy import stats

def peek_sim(n_sims=1000, n=5000, peeks=10, base_rate=0.05, alpha=0.05, seed=42):
    rng = np.random.default_rng(seed)
    base_rate = 0.05
    alarms = 0
    for _ in range(n_sims):
        a = rng.binomial(1, base_rate, n)
        b = rng.binomial(1, base_rate, n)
        for k in range (1, peeks + 1):
            m = n * k // peeks
            if stats.ttest_ind(a[:m], b[:m]).pvalue < alpha:
                alarms += 1
                break
    return alarms / n_sims