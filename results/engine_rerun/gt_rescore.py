"""ground_truth_rerun.md's three re-scores (from .scratch/dg_scripts/score_live*.py), one script.
argv[1] = the repo whose tools to use (main = engine, wt-old with DG_HASTE=old = old)."""
import sys
sys.path.insert(0, sys.argv[1] + "/tools")
import petrus_round3 as r3, petrus_burst as pb, parallel
A = {"Armor LIVE(12-21)": ["Decay","Justice","Ambition","Adamance","Defiance","Subjugation"],
     "Armor NEW": ["Ambition","Decay","Justice","Adamance","Defiance","Subjugation"],
     "Armor NEW2": ["Subjugation","Decay","Justice","Adamance","Defiance","Ambition"],
     "Armor LIVE TODAY": ["Decay","Vengeance","Ambition","Subjugation","Adamance","Defiance"]}
S = {"Scaling LIVE(12-21) Strife>Subj>Decay>Justice>Ramp>Faith": ["Strife","Subjugation","Decay","Justice","Rampancy","Faith"],
     "Scaling A Strife>Subj>Justice>Decay>Ramp>Faith": ["Strife","Subjugation","Justice","Decay","Rampancy","Faith"],
     "Scaling D Strife>Justice>Subj>Prosp>Rebirth>Decay": ["Strife","Justice","Subjugation","Prosperity","Rebirth","Decay"],
     "Scaling LIVE TODAY": ["Strife","Subjugation","Judgement","Decay","Faith","Rampancy"]}
B = {"Burst LIVE(12-21) Pot>Destr>Conq>Divin>Judg>Rage": ["Potency","Destruction","Conquest","Divinity","Judgement","Rage"],
     "Burst H Pot>Destr>Judg>Conq>Divin>Rage": ["Potency","Destruction","Judgement","Conquest","Divinity","Rage"],
     "Burst NEW(has Decay) Destr>Decay>Judg>Pot>Justice>Rage": ["Destruction","Decay","Judgement","Potency","Justice","Rage"],
     "Burst LIVE TODAY": ["Destruction","Judgement","Rage","Potency","Conquest","Divinity"],
     "Burst Divinity 3rd": ["Destruction","Judgement","Divinity","Rage","Potency","Conquest"]}
if __name__ == "__main__":
    ctx = r3.Ctx()
    for D in (A, S):
        for (n, o), r in zip(D.items(), ctx.score(list(D.values()))):
            print(f"{n:58s} {r['score']:+.3f} core {r['core']:+.3f} full {r['full']:+.3f} duel16 {r['duel16']:+.3f}", flush=True)
    for (n, o), r in zip(B.items(), pb.Burst(ctx).score(list(B.values()))):
        print(f"{n:58s} kill11 {r['ttk11']:.2f}s kill16 {r['ttk16']:.2f}s duel16 {r['margin16']:+.3f}", flush=True)
    parallel.shutdown()
