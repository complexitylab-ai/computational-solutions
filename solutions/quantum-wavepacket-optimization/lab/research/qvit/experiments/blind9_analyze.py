"""Blind analysis of QVIT-H9 (PROTOCOL.md, Amendment 16). Writes results/BLIND_H9.md and results/blind_h9.png."""
import numpy as np
from complexitylab import runner
from complexitylab.analysis.measures import score
from run_blind9 import INST, F, SEEDS, ipop_task, qvit_task
from qiopt import experiment as E
store = runner.RunStore("store/blind9.sqlite")
G5 = {"1 (f1–f5)": range(1, 6), "2 (f6–f9)": range(6, 10), "3 (f10–f14)": range(10, 15), "4 (f15–f19)": range(15, 20), "5 (f20–f24)": range(20, 25)}
def arr(mk, d, seeds):          # (functions, instances, seeds) of fraction of targets, %
    keys = {(f, i, s): runner.run_key(mk(f, d, i, s)["identity"]) for f in F for i in INST for s in seeds}
    got = store.get_many(keys.values())
    return np.array([[[100 * score(np.array(got[keys[(f, i, s)]]["hits"])) for s in seeds] for i in INST] for f in F])
def boot(delta_i, n=10000, seed=0):  # delta_i: per-instance values (15); mean and 95% CI over instances
    rng = np.random.default_rng(seed); idx = rng.integers(0, delta_i.size, size=(n, delta_i.size))
    b = delta_i[idx].mean(axis=1); return delta_i.mean(), np.percentile(b, 2.5), np.percentile(b, 97.5)
out = ["# Слепая проверка QVIT-H9 против IPOP-CMA-ES", "",
       "24 функции BBOB, d = 5 и 20, экземпляры 171–185, по два сида на экземпляр у обоих алгоритмов, бюджет 10⁴·d, доля из 51 цели. "
       "Код заморожен до прогона (FREEZE_H9.txt). Протокол: PROTOCOL.md, Поправка 16.", ""]
verdict = True; verdict_stat = True; rows_png = {}; speed = []
for d in (5, 20):
    q = arr(qvit_task, d, SEEDS); ip = arr(ipop_task, d, SEEDS)
    qm, im = q.mean(axis=2), ip.mean(axis=2)                     # (F, I): seed-averaged
    noise = ip[:, :, 0] - ip[:, :, 1]                             # IPOP seed0 - seed1
    out += [f"## d = {d}", "", "| | QVIT-H9 | IPOP | Δ, п.п. [95% ДИ] | точечный порог | выполнен | значимая просадка (ДИ < 0) | шум IPOP (сид 0 − сид 1) [95% ДИ] |", "|---|---|---|---|---|---|---|---|"]
    m, lo, hi = boot((qm - im).mean(axis=0)); nm, nlo, nhi = boot(noise.mean(axis=0))
    thr_ok = (m >= 2.0) if d == 20 else (m > 0.0); verdict &= thr_ok
    out.append(f"| **среднее, 24 функции** | {qm.mean():.1f}% | {im.mean():.1f}% | **{m:+.2f}** [{lo:+.2f}, {hi:+.2f}] | {'≥ +2' if d == 20 else '> 0'} | {'да' if thr_ok else '**нет**'} | — | {nm:+.2f} [{nlo:+.2f}, {nhi:+.2f}] |")
    for g, fs in G5.items():
        idx = [f - 1 for f in fs]
        gm, glo, ghi = boot((qm[idx] - im[idx]).mean(axis=0)); ng, nglo, nghi = boot(noise[idx].mean(axis=0))
        ok = gm >= -2.0; verdict &= ok; sig = ghi < 0.0; verdict_stat &= not sig
        out.append(f"| группа {g} | {qm[idx].mean():.1f}% | {im[idx].mean():.1f}% | {gm:+.2f} [{glo:+.2f}, {ghi:+.2f}] | ≥ −2 | {'да' if ok else '**нет**'} | {'**да**' if sig else 'нет'} | {ng:+.2f} [{nglo:+.2f}, {nghi:+.2f}] |")
    out += ["", "По функциям (среднее по экземплярам и сидам, %): " + "; ".join(f"f{f} {qm[f-1].mean():.0f}/{im[f-1].mean():.0f}" for f in F), ""]
    out += ["Цена возбуждений на гладких и «острых» функциях (Δ, п.п.): " + "; ".join(f"f{f} {(qm[f-1]-im[f-1]).mean():+.1f}" for f in (10, 11, 12, 13, 14, 18)), ""]
    rows_png[d] = (qm.mean(axis=1), im.mean(axis=1))
    from complexitylab.analysis.measures import auc
    def hits(mk, f):
        keys = [runner.run_key(mk(f, d, i, s)["identity"]) for i in INST for s in SEEDS]; g = store.get_many(keys)
        return np.array([g[k]["hits"] for k in keys])
    for f in (1, 10, 12):
        hq, hi_ = hits(qvit_task, f), hits(ipop_task, f)
        lq = np.median(np.where(hq[:, -1] >= 0, hq[:, -1], np.inf)); li = np.median(np.where(hi_[:, -1] >= 0, hi_[:, -1], np.inf))
        speed.append(f"f{f}, d = {d}: H9 {lq:.0f}, IPOP {li:.0f}, отношение {lq/li:.2f}")
    aq = np.mean([auc(hits(qvit_task, f), d).mean() for f in F]); ai = np.mean([auc(hits(ipop_task, f), d).mean() for f in F])
    speed.append(f"средний AUC по 24 функциям, d = {d}: H9 {aq:.3f}, IPOP {ai:.3f}")
out += ["## Цена по скорости (медиана вычислений до 10⁻⁸; AUC)", ""] + [f"- {x}" for x in speed] + [""]
out += [f"## Итог", "", f"- Точечные критерии (а): {'все выполнены' if verdict else 'выполнены не все'}.",
        f"- Статистический критерий для групп (б): {'значимых просадок нет' if verdict_stat else 'есть значимая просадка'}.", ""]
open("results/BLIND_H9.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, axes = plt.subplots(2, 1, figsize=(12, 7), sharey=True)
for ax, d in zip(axes, (5, 20)):
    a, b = rows_png[d]; x = np.arange(24); w = 0.38
    ax.bar(x - w/2, b, w, color="#9aa0a6", label="IPOP-CMA-ES"); ax.bar(x + w/2, a, w, color="#1f77b4", label="QVIT-H9 (квантовые механизмы)")
    ax.set_xticks(x); ax.set_xticklabels([f"f{f}" for f in F], fontsize=8); ax.set_ylim(0, 100); ax.set_ylabel("доля целей, %")
    ax.set_title(f"d = {d}: {b.mean():.1f}% → {a.mean():.1f}% в среднем"); ax.spines[["top", "right"]].set_visible(False)
h_, l_ = axes[0].get_legend_handles_labels(); fig.legend(h_, l_, ncol=2, frameon=False, loc="lower center")
fig.suptitle("Слепая проверка QVIT-H9: экземпляры 171–185, по два сида"); fig.tight_layout(rect=[0, 0.05, 1, 1]); fig.savefig("results/blind_h9.png", dpi=130)
