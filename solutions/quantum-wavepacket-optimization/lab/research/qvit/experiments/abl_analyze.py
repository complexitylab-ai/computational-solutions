import numpy as np
from complexitylab import runner
from qiopt import experiment as E
import qcore_abl as A, run_abl as R
from complexitylab.analysis.measures import score
st = runner.RunStore("store/abl.sqlite"); rng = np.random.default_rng(0)
def S(t): return 100 * score(np.array(st.get(runner.run_key(t["identity"]))["hits"]))
names = ["ipop"] + list(A.VARIANTS); tab = {}
for f, d in R.CELLS:
    tab[(f, d, "ipop")] = np.array([S(E.cma_task(f, d, i)) for i in R.INST])
    for v in A.VARIANTS: tab[(f, d, v)] = np.array([S(A.task(f, d, i, variant=v)) for i in R.INST])
def ci(x):
    b = [x[rng.integers(0, len(x), len(x))].mean() for _ in range(4000)]; return np.percentile(b, [2.5, 97.5])
L = ["# Диагностика: откуда выигрыш H9 на f21/f22 (Поправка 17)", "",
     "Рабочие экземпляры 11–30, один сид, бюджет 10⁴·d. Доля целей, %. В скобках — разница с V0 и 95% ДИ (парный бутстрэп по экземплярам).", "",
     "| вариант | " + " | ".join(f"f{f} d={d}" for f, d in R.CELLS) + " | сумма разрыва |", "|---|" + "---|" * (len(R.CELLS) + 1)]
gap0 = sum(tab[(f, d, "V0")].mean() - tab[(f, d, "ipop")].mean() for f, d in R.CELLS)
for v in names:
    cells = []
    for f, d in R.CELLS:
        x = tab[(f, d, v)]
        if v == "V0": cells.append(f"**{x.mean():.1f}**")
        else:
            dd = x - tab[(f, d, "V0")]; lo, hi = ci(dd); cells.append(f"{x.mean():.1f} ({dd.mean():+.1f} [{lo:+.1f}; {hi:+.1f}])")
    g = sum(tab[(f, d, v)].mean() - tab[(f, d, "ipop")].mean() for f, d in R.CELLS)
    share = "" if v in ("V0", "ipop") else f", снято {100*(gap0-g)/gap0:.0f}%"
    L.append(f"| {v} | " + " | ".join(cells) + f" | {g:+.1f}{share} |")
open("results/ABLATION_F21_F22.md", "w").write("\n".join(L) + "\n"); print("\n".join(L))
