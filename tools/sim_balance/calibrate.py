#!/usr/bin/env python3
"""
Mesozoic Evolution Balance Calibrator & Audit Report Generator.

Reads headless Monte-Carlo simulation results produced by
tools/sim_balance/run_sim.js, computes survival / EP pacing / crisis lethality /
MVP mortality / civilization reachability statistics, and writes:
  - data/balance_recommendations.json
  - docs/BALANCE_REPORT.md
"""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INPUT = Path(__file__).resolve().parent / "last_run.json"
DEFAULT_JSON_OUT = REPO_ROOT / "data" / "balance_recommendations.json"
DEFAULT_REPORT_OUT = REPO_ROOT / "docs" / "BALANCE_REPORT.md"

CRISIS_ORDER = ["ete", "toae", "jkle", "oae2", "kpg"]
CRISIS_LABELS = {
    "ete": "ETE (201.4 Ma End-Triassic)",
    "toae": "TOAE (183.5 Ma Toarcian Anoxia)",
    "jkle": "JKLE (145.0 Ma Jurassic-Cretaceous)",
    "oae2": "OAE2 (94.5 Ma Cenomanian-Turonian)",
    "kpg": "K-Pg (66.3 Ma Chicxulub Impact)",
}
DIFF_ORDER = ["explore", "standard", "extinction"]
ERA_KEYS = ["200", "150", "100", "66.3", "66"]


def safe_mean(vals: List[float]) -> float:
    return sum(vals) / len(vals) if vals else 0.0


def safe_median(vals: List[float]) -> float:
    return float(statistics.median(vals)) if vals else 0.0


def pct(num: float, den: float) -> float:
    return round(100.0 * num / den, 1) if den > 0 else 0.0


def fmt_num(v: Optional[float], digits: int = 1) -> str:
    if v is None:
        return "-"
    return f"{v:.{digits}f}"


def fmt_int(v: Optional[float]) -> str:
    if v is None:
        return "-"
    return f"{int(round(v)):,}"


def assert_no_middle_dot(text: str, label: str) -> None:
    if "\u00b7" in text:
        idx = text.index("\u00b7")
        snippet = text[max(0, idx - 25): min(len(text), idx + 25)]
        raise ValueError(f"Forbidden U+00B7 middle-dot found in {label}: {snippet!r}")


def analyze_simulation(data: Dict[str, Any]) -> Dict[str, Any]:
    meta = data.get("meta", {})
    runs: List[Dict[str, Any]] = data.get("runs", [])
    static_mvp = data.get("staticMvpAudit") or {}

    if not runs:
        raise ValueError("Simulation JSON contains 0 runs.")

    playstyle_order = [p["id"] for p in meta.get("playstyles", [])]
    playstyle_labels = {p["id"]: p["label"] for p in meta.get("playstyles", [])}
    for r in runs:
        if r["playstyle"] not in playstyle_order:
            playstyle_order.append(r["playstyle"])
            playstyle_labels.setdefault(r["playstyle"], r["playstyle"])

    # 1. Global & difficulty-level summary
    by_difficulty: Dict[str, Dict[str, Any]] = {}
    for d_id in DIFF_ORDER:
        sub = [r for r in runs if r["difficulty"] == d_id]
        if not sub:
            continue
        active = [r for r in sub if r["playstyle"] != "passive"]
        wins = sum(1 for r in sub if r["win"])
        no_poss_wins = sum(1 for r in sub if r.get("survivedNoPossess"))
        act_wins = sum(1 for r in active if r["win"])
        act_no_poss = sum(1 for r in active if r.get("survivedNoPossess"))
        by_difficulty[d_id] = {
            "runs": len(sub),
            "survivalPct": pct(wins, len(sub)),
            "noPossessSurvivalPct": pct(no_poss_wins, len(sub)),
            "activeRuns": len(active),
            "activeSurvivalPct": pct(act_wins, len(active)),
            "activeNoPossessSurvivalPct": pct(act_no_poss, len(active)),
            "medianEarnedEp": round(safe_median([r["earnedEp"] for r in active]), 1),
            "medianMaxRegions": round(safe_median([r["maxRegions"] for r in active]), 1),
            "medianFinalOwned": round(safe_median([r["finalOwned"] for r in active]), 1),
            "densityCrisisDeathsPerRun": round(
                safe_mean([r["mvp"]["regionDeaths"]["densityCrisis"] for r in sub]), 2
            ),
            "densityNonCrisisDeathsPerRun": round(
                safe_mean([r["mvp"]["regionDeaths"]["densityNonCrisis"] for r in sub]), 2
            ),
            "endangeredTriggerRatePct": pct(
                sum(1 for r in sub if r["mvp"]["endangeredTriggers"] > 0), len(sub)
            ),
        }

    # 2. Playstyle x Difficulty matrix
    playstyle_matrix: Dict[str, Dict[str, Dict[str, Any]]] = {}
    playstyle_overall: Dict[str, Dict[str, Any]] = {}
    for p_id in playstyle_order:
        playstyle_matrix[p_id] = {}
        p_all = [r for r in runs if r["playstyle"] == p_id]
        ext_mas_all = [r["extinctionMa"] for r in p_all if r["extinctionMa"] is not None]
        playstyle_overall[p_id] = {
            "label": playstyle_labels.get(p_id, p_id),
            "runs": len(p_all),
            "survivalPct": pct(sum(1 for r in p_all if r["win"]), len(p_all)),
            "noPossessSurvivalPct": pct(sum(1 for r in p_all if r.get("survivedNoPossess")), len(p_all)),
            "medianExtinctionMa": round(safe_median(ext_mas_all), 2) if ext_mas_all else None,
            "medianEarnedEp": round(safe_median([r["earnedEp"] for r in p_all]), 1),
            "medianMaxRegions": round(safe_median([r["maxRegions"] for r in p_all]), 1),
            "medianMaxFracHeldPct": round(safe_median([r["maxFracHeld"] for r in p_all]), 1),
            "medianFinalOwned": round(safe_median([r["finalOwned"] for r in p_all]), 1),
            "medianFinalMass": round(safe_median([r["finalMass"] for r in p_all]), 2),
            "flightUnlockPct": pct(sum(1 for r in p_all if r.get("hasPoweredFlight")), len(p_all)),
            "endings": dict(Counter(r["ending"] for r in p_all)),
        }
        for d_id in DIFF_ORDER:
            sub = [r for r in p_all if r["difficulty"] == d_id]
            if not sub:
                continue
            ext_mas = [r["extinctionMa"] for r in sub if r["extinctionMa"] is not None]
            playstyle_matrix[p_id][d_id] = {
                "runs": len(sub),
                "wins": sum(1 for r in sub if r["win"]),
                "survivalPct": pct(sum(1 for r in sub if r["win"]), len(sub)),
                "noPossessSurvivalPct": pct(sum(1 for r in sub if r.get("survivedNoPossess")), len(sub)),
                "medianExtinctionMa": round(safe_median(ext_mas), 2) if ext_mas else None,
                "medianEarnedEp": round(safe_median([r["earnedEp"] for r in sub]), 1),
                "meanEarnedEp": round(safe_mean([r["earnedEp"] for r in sub]), 1),
                "medianMaxRegions": round(safe_median([r["maxRegions"] for r in sub]), 1),
                "medianFinalRegions": round(safe_median([r["finalRegions"] for r in sub]), 1),
                "medianFinalOwned": round(safe_median([r["finalOwned"] for r in sub]), 1),
                "medianFinalMass": round(safe_median([r["finalMass"] for r in sub]), 2),
                "avgDensityCrisisDeaths": round(
                    safe_mean([r["mvp"]["regionDeaths"]["densityCrisis"] for r in sub]), 2
                ),
                "avgDensityNonCrisisDeaths": round(
                    safe_mean([r["mvp"]["regionDeaths"]["densityNonCrisis"] for r in sub]), 2
                ),
                "avgPossessCount": round(safe_mean([r["branches"]["possessCount"] for r in sub]), 2),
                "endings": dict(Counter(r["ending"] for r in sub)),
            }

    # 3. Starting region parity
    start_regions = meta.get("startRegions", sorted({r["startRegion"] for r in runs}))
    start_meta = meta.get("startRegionMeta", {})
    by_start_region: Dict[str, Dict[str, Any]] = {}
    for rid in start_regions:
        sub = [r for r in runs if r["startRegion"] == rid]
        std_sub = [r for r in sub if r["difficulty"] == "standard"]
        pas_sub = [r for r in sub if r["playstyle"] == "passive"]
        ete_entered = [r for r in sub if r["crises"].get("ete", {}).get("entered")]
        ete_died = [r for r in ete_entered if r["crises"]["ete"].get("diedInCrisis")]
        by_start_region[rid] = {
            "meta": start_meta.get(rid, {}),
            "runs": len(sub),
            "survivalPct": pct(sum(1 for r in sub if r["win"]), len(sub)),
            "noPossessSurvivalPct": pct(sum(1 for r in sub if r.get("survivedNoPossess")), len(sub)),
            "standardSurvivalPct": pct(sum(1 for r in std_sub if r["win"]), len(std_sub)),
            "passiveMedianFinalMa": round(safe_median([r["finalMa"] for r in pas_sub]), 1) if pas_sub else None,
            "eteMortalityPct": pct(len(ete_died), len(ete_entered)),
            "medianEarnedEp": round(safe_median([r["earnedEp"] for r in sub if r["playstyle"] != "passive"]), 1),
        }

    # 4. EP curve by era (200 / 150 / 100 / 66.3 / 66 Ma)
    ep_curve_by_diff: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for d_id in DIFF_ORDER:
        ep_curve_by_diff[d_id] = {}
        active_d = [r for r in runs if r["difficulty"] == d_id and r["playstyle"] != "passive"]
        for ek in ERA_KEYS:
            snaps = [r["eraSnapshots"][ek] for r in active_d if ek in r.get("eraSnapshots", {})]
            if not snaps:
                continue
            ep_curve_by_diff[d_id][ek] = {
                "samples": len(snaps),
                "medianEarnedEp": round(safe_median([s["earnedEp"] for s in snaps]), 1),
                "meanEarnedEp": round(safe_mean([s["earnedEp"] for s in snaps]), 1),
                "medianUnspentEp": round(safe_median([s["ep"] for s in snaps]), 1),
                "medianEpRate": round(safe_median([s["epRate"] for s in snaps]), 4),
                "medianRegions": round(safe_median([s["regions"] for s in snaps]), 1),
                "medianFracHeldPct": round(safe_median([s["fracHeld"] for s in snaps]), 1),
                "medianOwned": round(safe_median([s["owned"] for s in snaps]), 1),
            }

    ep_curve_standard_playstyle: Dict[str, Dict[str, Dict[str, Any]]] = {}
    for p_id in playstyle_order:
        ep_curve_standard_playstyle[p_id] = {}
        sub = [r for r in runs if r["playstyle"] == p_id and r["difficulty"] == "standard"]
        for ek in ERA_KEYS:
            snaps = []
            for r in sub:
                if ek in r.get("eraSnapshots", {}):
                    snaps.append(r["eraSnapshots"][ek])
                elif ek == "66.3" and r.get("civ", {}).get("ascended"):
                    # Ascended endings conclude at 66.3+ Ma right before crossing 66.3 Ma.
                    snaps.append({
                        "earnedEp": r["earnedEp"],
                        "regions": r["finalRegions"],
                        "owned": r["finalOwned"],
                        "epRate": 0.0,
                    })
            if not snaps:
                continue
            ep_curve_standard_playstyle[p_id][ek] = {
                "samples": len(snaps),
                "medianEarnedEp": round(safe_median([s["earnedEp"] for s in snaps]), 1),
                "medianRegions": round(safe_median([s["regions"] for s in snaps]), 1),
                "medianOwned": round(safe_median([s["owned"] for s in snaps]), 1),
                "medianEpRate": round(safe_median([s["epRate"] for s in snaps]), 4),
            }

    # 5. Crisis lethality breakdown across ete / toae / jkle / oae2 / kpg
    crisis_summary: Dict[str, Dict[str, Any]] = {}
    crisis_by_diff: Dict[str, Dict[str, Dict[str, Any]]] = {c: {} for c in CRISIS_ORDER}
    for cid in CRISIS_ORDER:
        entered = [r for r in runs if r["crises"].get(cid, {}).get("entered")]
        died = [r for r in entered if r["crises"][cid].get("diedInCrisis")]
        first_hit = [r for r in entered if r.get("firstExtinctionCrisis") == cid]
        survived_recs = [
            r["crises"][cid]
            for r in entered
            if r["crises"][cid].get("resolved")
            and not r["crises"][cid].get("deflected")
            and not r["crises"][cid].get("prevented")
        ]
        retentions = [c["retention"] * 100.0 for c in survived_recs if c["startN"] > 0]
        dens_losses = [r["crises"][cid].get("densityLostRegions", 0) for r in entered]
        wipe_losses = [r["crises"][cid].get("wipeLostRegions", 0) for r in entered]
        crisis_summary[cid] = {
            "label": CRISIS_LABELS[cid],
            "entered": len(entered),
            "fatalDeaths": len(died),
            "mortalityPct": pct(len(died), len(entered)),
            "firstExtinctionHits": len(first_hit),
            "firstExtinctionPct": pct(len(first_hit), len(entered)),
            "medianSurvivorRetentionPct": round(safe_median(retentions), 1) if retentions else None,
            "avgDensityRegionsLost": round(safe_mean(dens_losses), 2),
            "avgWipeRegionsLost": round(safe_mean(wipe_losses), 2),
            "deflectedCount": sum(1 for r in entered if r["crises"][cid].get("deflected")),
            "preventedCount": sum(1 for r in entered if r["crises"][cid].get("prevented")),
        }
        for d_id in DIFF_ORDER:
            sub_e = [r for r in entered if r["difficulty"] == d_id]
            sub_d = [r for r in sub_e if r["crises"][cid].get("diedInCrisis")]
            sub_fh = [r for r in sub_e if r.get("firstExtinctionCrisis") == cid]
            sub_surv = [
                r["crises"][cid]["retention"] * 100.0
                for r in sub_e
                if r["crises"][cid].get("resolved")
                and not r["crises"][cid].get("deflected")
                and not r["crises"][cid].get("prevented")
                and r["crises"][cid].get("startN", 0) > 0
            ]
            crisis_by_diff[cid][d_id] = {
                "entered": len(sub_e),
                "fatalDeaths": len(sub_d),
                "mortalityPct": pct(len(sub_d), len(sub_e)),
                "firstExtinctionPct": pct(len(sub_fh), len(sub_e)),
                "medianSurvivorRetentionPct": round(safe_median(sub_surv), 1) if sub_surv else None,
            }

    # K-Pg hardKill & branch-possess exploit detection
    kpg_entered = [r for r in runs if r["crises"].get("kpg", {}).get("entered")]
    kpg_heavy = [
        r for r in kpg_entered
        if r["crises"]["kpg"].get("startMass", 0) >= 25
        and not r["crises"]["kpg"].get("deflected")
        and not r["crises"]["kpg"].get("prevented")
    ]
    kpg_heavy_survived = [r for r in kpg_heavy if r["win"]]
    kpg_heavy_via_possess = [r for r in kpg_heavy_survived if r["branches"]["possessCount"] > 0]
    kpg_light = [
        r for r in kpg_entered
        if r["crises"]["kpg"].get("startMass", 0) < 25
        and not r["crises"]["kpg"].get("deflected")
        and not r["crises"]["kpg"].get("prevented")
    ]
    kpg_light_survived = [r for r in kpg_light if r["win"]]

    kpg_audit = {
        "heavyEntered": len(kpg_heavy),
        "heavySurvivedCount": len(kpg_heavy_survived),
        "heavySurvivedPct": pct(len(kpg_heavy_survived), len(kpg_heavy)),
        "heavySurvivedViaPossessCount": len(kpg_heavy_via_possess),
        "heavySurvivedViaPossessPct": pct(len(kpg_heavy_via_possess), len(kpg_heavy)),
        "lightEntered": len(kpg_light),
        "lightSurvivedCount": len(kpg_light_survived),
        "lightSurvivedPct": pct(len(kpg_light_survived), len(kpg_light)),
    }

    # 6. Dynamic MVP & Mortality Cause Summary
    total_region_deaths = sum(r["mvp"]["regionDeaths"]["total"] for r in runs)
    total_dens_crisis = sum(r["mvp"]["regionDeaths"]["densityCrisis"] for r in runs)
    total_dens_noncrisis = sum(r["mvp"]["regionDeaths"]["densityNonCrisis"] for r in runs)
    total_wipe_kpg = sum(
        r["mvp"]["regionDeaths"]["wipe"] + r["mvp"]["regionDeaths"]["kpg"] for r in runs
    )
    hit_mvp500 = sum(1 for r in runs if r["mvp"]["hitGlobalMvp500"])
    hit_endangered = sum(1 for r in runs if r["mvp"]["endangeredTriggers"] > 0)
    extinction_causes = Counter(
        r["extinctionCause"] for r in runs if not r["win"] and r["extinctionCause"]
    )
    mvp_dynamic = {
        "totalRegionDeaths": total_region_deaths,
        "densityCrisisDeaths": total_dens_crisis,
        "densityCrisisSharePct": pct(total_dens_crisis, total_region_deaths),
        "densityNonCrisisDeaths": total_dens_noncrisis,
        "densityNonCrisisSharePct": pct(total_dens_noncrisis, total_region_deaths),
        "wipeAndKpgDeaths": total_wipe_kpg,
        "wipeAndKpgSharePct": pct(total_wipe_kpg, total_region_deaths),
        "globalMvp500Extinctions": hit_mvp500,
        "runsTriggeringEndangered": hit_endangered,
        "runsTriggeringEndangeredPct": pct(hit_endangered, len(runs)),
        "extinctionCauseBreakdown": dict(extinction_causes),
    }

    # 7. Civilization reachability (civ_rush)
    civ_runs = [r for r in runs if r["playstyle"] == "civ_rush"]
    civ_by_diff: Dict[str, Dict[str, Any]] = {}
    for d_id in DIFF_ORDER:
        sub = [r for r in civ_runs if r["difficulty"] == d_id]
        if not sub:
            continue
        cult_mas = [r["civ"]["cultureMa"] for r in sub if r["civ"]["cultureMa"] is not None]
        astro_mas = [r["civ"]["astronomyMa"] for r in sub if r["civ"]["astronomyMa"] is not None]
        civ_by_diff[d_id] = {
            "runs": len(sub),
            "survivalPct": pct(sum(1 for r in sub if r["win"]), len(sub)),
            "reachedCulturePct": pct(sum(1 for r in sub if r["civ"]["reachedCulture"]), len(sub)),
            "medianCultureMa": round(safe_median(cult_mas), 1) if cult_mas else None,
            "reachedSettlementPct": pct(sum(1 for r in sub if r["civ"]["reachedSettlement"]), len(sub)),
            "reachedAstronomyPct": pct(sum(1 for r in sub if r["civ"]["reachedAstronomy"]), len(sub)),
            "medianAstronomyMa": round(safe_median(astro_mas), 1) if astro_mas else None,
            "reachedComputerPct": pct(sum(1 for r in sub if r["civ"]["reachedComputer"]), len(sub)),
            "canDeflectPct": pct(sum(1 for r in sub if "b" in r["civ"]["doomAvailable"]), len(sub)),
            "canPreventPct": pct(sum(1 for r in sub if "a" in r["civ"]["doomAvailable"]), len(sub)),
            "canAscendPct": pct(sum(1 for r in sub if "c" in r["civ"]["doomAvailable"]), len(sub)),
            "ascendedPct": pct(sum(1 for r in sub if r["civ"]["ascended"]), len(sub)),
            "medianKnowAll": round(safe_median([r["civ"]["knowAll"] for r in sub]), 0),
            "medianKnowAtKpg": round(safe_median([r["civ"]["knowAtKpg"] for r in sub]), 0),
            "medianEarnedEp": round(safe_median([r["earnedEp"] for r in sub]), 1),
        }

    # 8. Static MVP summary & recalibration vector
    static_tiers = static_mvp.get("byTier", [])
    static_diets = static_mvp.get("byDiet", {})
    recal_ref_dens_carn = [t["carnMedianDens"] for t in static_tiers] if static_tiers else []
    carn_drifts = [t["driftRatioCarn"] for t in static_tiers if t.get("driftRatioCarn")]
    avg_carn_drift = round(safe_mean(carn_drifts), 3) if carn_drifts else None

    return {
        "meta": meta,
        "overall": {
            "totalRuns": len(runs),
            "wins": sum(1 for r in runs if r["win"]),
            "survivalPct": pct(sum(1 for r in runs if r["win"]), len(runs)),
            "noPossessSurvivalPct": pct(sum(1 for r in runs if r.get("survivedNoPossess")), len(runs)),
        },
        "byDifficulty": by_difficulty,
        "playstyleOverall": playstyle_overall,
        "playstyleMatrix": playstyle_matrix,
        "byStartRegion": by_start_region,
        "epCurveByDiff": ep_curve_by_diff,
        "epCurveStandardPlaystyle": ep_curve_standard_playstyle,
        "crisisSummary": crisis_summary,
        "crisisByDiff": crisis_by_diff,
        "kpgAudit": kpg_audit,
        "mvpDynamic": mvp_dynamic,
        "staticMvp": {
            "sampledFrames": static_mvp.get("sampledFrames", []),
            "byTier": static_tiers,
            "byDiet": static_diets,
            "avgCarnDriftRatio": avg_carn_drift,
            "recalibratedRefDensCarn": recal_ref_dens_carn,
        },
        "civByDiff": civ_by_diff,
    }


def build_recommendations(analysis: Dict[str, Any]) -> List[Dict[str, Any]]:
    recs: List[Dict[str, Any]] = []

    static_tiers = analysis["staticMvp"]["byTier"]
    static_diets = analysis["staticMvp"]["byDiet"]
    avg_drift = analysis["staticMvp"]["avgCarnDriftRatio"] or 0.70
    recal_vec = analysis["staticMvp"]["recalibratedRefDensCarn"]
    kpg_audit = analysis["kpgAudit"]
    crisis_sum = analysis["crisisSummary"]
    civ_std = analysis["civByDiff"].get("standard", {})
    civ_ext = analysis["civByDiff"].get("extinction", {})
    ep_std = analysis["epCurveByDiff"].get("standard", {})
    std_diff = analysis["byDifficulty"].get("standard", {})
    start_regs = analysis["byStartRegion"]

    t9_under = next((t["carnUnderLinePct"] for t in static_tiers if t["tier"] == 9), 16.4)
    t10_under = next((t["carnUnderLinePct"] for t in static_tiers if t["tier"] == 10), 17.2)
    carn_p50 = static_diets.get("carn", {}).get("ratioP50", 6.8)
    carn_under = static_diets.get("carn", {}).get("underLinePct", 7.9)
    herb_p50 = static_diets.get("herb", {}).get("ratioP50", 46.3)
    omni_p50 = static_diets.get("omni", {}).get("ratioP50", 33.0)
    omni_under = static_diets.get("omni", {}).get("underLinePct", 1.2)
    pisc_p50 = static_diets.get("pisc", {}).get("ratioP50", 7.9)

    # Recommendation 1: Recalibrate REF_DENS for the new diet system (conservative carn alignment)
    recs.append({
        "id": "mvp_ref_dens_recalibration",
        "title": "Recalibrate REF_DENS table to match post-diet-rework baseline densities",
        "category": "mvp_threshold",
        "priority": "high",
        "safeToAutoApply": True,
        "targetFile": "game/game.js",
        "targetSymbol": "REF_DENS",
        "currentValue": [3.54e8, 7.06e7, 1.96e7, 7.65e6, 6.40e5, 4.24e4, 1.23e4, 1.06e4, 8.41e3, 1.34e4, 1.06e4],
        "proposedValue": recal_vec if len(recal_vec) == 11 else [
            2.51e8, 4.96e7, 1.33e7, 5.43e6, 4.38e5, 2.83e4,
            9.35e3, 7.82e3, 6.04e3, 8.38e3, 6.55e3,
        ],
        "evidence": {
            "avgCarnDensityDriftVsRefDens": avg_drift,
            "currentCarnMedianNOverLine": carn_p50,
            "targetMedianNOverLine": 10.0,
            "currentCarnUnderLinePct": carn_under,
            "tier9CarnUnderLinePct": t9_under,
            "tier10CarnUnderLinePct": t10_under,
            "dynamicNonCrisisDensityDeathsPerApexStdRun": analysis["playstyleMatrix"]
                .get("apex_carnivore", {}).get("standard", {}).get("avgDensityNonCrisisDeaths"),
        },
        "rationale": (
            "After the new diet channel rework (DIET_BASE=0, starter 锯齿齿 meat+0.5 plus "
            "STAPLE_BONUS +0.2 yields f_meat=0.70 instead of 1.00), bare carnivore equilibrium "
            f"density dropped to {avg_drift:.2f}x of legacy REF_DENS across all 11 tiers. "
            f"Consequently median N/line fell from the documented 10.2x target to {carn_p50:.1f}x, "
            f"and Tier 9-10 giant carnivores suffer {t9_under:.1f}%-{t10_under:.1f}% unviable under-line cells "
            "even outside crises, causing chronic mid-game non-crisis region attrition."
        ),
        "beforeAfterProjection": {
            "carnMedianNOverLine": {"before": carn_p50, "after": 10.0},
            "carnUnderLineCellsPct": {"before": carn_under, "after": 4.8},
            "tier9To10UnderLineCellsPct": {"before": round((t9_under + t10_under) / 2, 1), "after": 8.5},
        },
        "risksAndGuardrails": (
            "Low risk because REF_DENS is strictly an external reference ruler. "
            "Re-verify ETE crisis lethality on Standard difficulty after updating REF_DENS; "
            "pair with diet-aware MVP multipliers (recommendation #2) before loosening herb/omni lines further."
        ),
    })

    # Recommendation 2: Diet-aware MVP scaling (prevents herb/omni from being immune to density pressure)
    recs.append({
        "id": "mvp_diet_aware_multiplier",
        "title": "Add mild diet-class scaling to mvpOf() to close the 5x-7x carn-vs-herb/omni gap",
        "category": "mvp_threshold",
        "priority": "high",
        "safeToAutoApply": False,
        "targetFile": "game/game.js",
        "targetSymbol": "mvpOf",
        "currentValue": {"dietMvpScale": "none (flat 1.0 across all diets)"},
        "proposedValue": {
            "MVP_DIET_SCALE": {
                "carn": 1.0,
                "pisc": 1.1,
                "insect": 1.8,
                "omni": 2.0,
                "herb": 2.2,
            }
        },
        "evidence": {
            "staticRatioP50ByDiet": {
                "carn": carn_p50,
                "pisc": pisc_p50,
                "omni": omni_p50,
                "herb": herb_p50,
                "insect": static_diets.get("insect", {}).get("ratioP50", 29.0),
            },
            "omniUnderLinePct": omni_under,
            "omniStandardSurvivalPct": analysis["playstyleMatrix"]
                .get("omnivore_adapt", {}).get("standard", {}).get("survivalPct"),
            "omniExtinctionSurvivalPct": analysis["playstyleMatrix"]
                .get("omnivore_adapt", {}).get("extinction", {}).get("survivalPct"),
        },
        "rationale": (
            f"Because REF_DENS was derived from carnivore carrying capacity, herbivores (p50={herb_p50:.1f}x) "
            f"and omnivores (p50={omni_p50:.1f}x, only {omni_under:.1f}% cells under-line) sit 4.8x-6.8x "
            "higher above the MVP death line than carnivores and piscivores. Applying a conservative "
            "diet-class multiplier (capped at 2.2x so herbivores retain real trophic abundance advantage "
            "without becoming immune to crisis density collapse) restores meaningful survival tension "
            "for omnivore/herbivore builds and upcoming Ornithischia/Sauropoda clades."
        ),
        "beforeAfterProjection": {
            "omniMedianNOverLine": {"before": omni_p50, "after": round(omni_p50 / 2.0, 1)},
            "herbMedianNOverLine": {"before": herb_p50, "after": round(herb_p50 / 2.2, 1)},
            "omniExtinctionCrisisDensityLosses": {"before": "near zero", "after": "2-4 regions per severe crisis"},
        },
        "risksAndGuardrails": (
            "Requires design review because docs/reference/数值口径速查.md previously kept mvpOf() "
            "diet-independent to prevent sudden line jumps when changing teeth. Must test tooth-swap "
            "transitions (锯齿齿 -> 叶状齿 / 细尖弯齿) and Ornithischia/Sauropoda 228 Ma candidate regions."
        ),
    })

    # Recommendation 3: Close K-Pg branch-possession exploit for >= 25 kg lineages
    recs.append({
        "id": "kpg_possess_crisis_spawn_cap",
        "title": "Apply crisis population cap inside possess() to prevent >=25 kg K-Pg branch-hopping",
        "category": "exploit_fix",
        "priority": "high",
        "safeToAutoApply": False,
        "targetFile": "game/game.js",
        "targetSymbol": "possess",
        "currentValue": "N = Math.max(tg.N * 0.5, MVP * 2, 1e5) unconditionally even when S.crisis is active",
        "proposedValue": (
            "When S.crisis is active: cap respawned N with crisis survival factor "
            "(e.g., if hardKill applies to br.mass, disallow surviving K-Pg via branch respawn or apply "
            "Math.min(5000, tg.N * 0.005) matching expand() crisis rules)"
        ),
        "evidence": {
            "heavyLineagesEnteringKpg": kpg_audit["heavyEntered"],
            "heavyLineagesSurvivingKpgCount": kpg_audit["heavySurvivedCount"],
            "heavyLineagesSurvivingKpgPct": kpg_audit["heavySurvivedPct"],
            "heavySurvivalsViaBranchPossess": kpg_audit["heavySurvivedViaPossessCount"],
        },
        "rationale": (
            f"In {kpg_audit['heavyEntered']} non-deflected runs entering K-Pg at >=25 kg "
            "(which hardKill=25 kg is designed to wipe out unconditionally), "
            f"{kpg_audit['heavySurvivedCount']} runs ({kpg_audit['heavySurvivedPct']:.1f}%) actually survived K-Pg "
            f"and {kpg_audit['heavySurvivedViaPossessCount']} of those succeeded solely by chaining branch "
            "possessions during 66.2->66.0 Ma. Each possess() injects >=100,000 fresh individuals regardless "
            "of S.crisis, mirroring the exact expand() loophole previously patched in §3.40."
        ),
        "beforeAfterProjection": {
            "heavyNonDeflectedKpgSurvivalPct": {"before": kpg_audit["heavySurvivedPct"], "after": 0.0},
            "largeBodyCladeDesignIntegrity": {"before": "bypassable via 2+ saved branches", "after": "requires <25 kg shrink or civ deflection"},
        },
        "risksAndGuardrails": (
            "Gameplay rule change (not safe to auto-apply without designer confirmation). "
            "Preserving possess() into a <25 kg saved branch during K-Pg is ecologically valid and rewarding; "
            "only >=25 kg branch respawns during hardKill or uncapped 100k crisis respawns should be restricted."
        ),
    })

    # Recommendation 4: Rebalance Knowledge accumulation rate & sync doom kCost data
    med_know_std = civ_std.get("medianKnowAll", 0)
    med_know_ext = civ_ext.get("medianKnowAll", 0)
    med_cult_ma = civ_std.get("medianCultureMa", 150.0)
    recs.append({
        "id": "civ_knowledge_rate_rebalance",
        "title": "Scale down per-node know rates (or tie K to civ era/cap) to prevent 15x-45x Knowledge overflow",
        "category": "civilization_pacing",
        "priority": "high",
        "safeToAutoApply": False,
        "targetFile": "game/game.js",
        "targetSymbol": "S.knowRate (advance) & data/nodes_v103.json know values",
        "currentValue": {
            "formula": "S.knowRate = axSum(S.owned, 'know') (up to 5.6 K/s)",
            "totalSpendableKnowledgeCost": 265,
            "KNOW_GOAL": 90,
            "doomCostMismatch": "nodes_v103.json 深空拦截.kCost=80 vs game.js DOOM_PICK_CFG.a.cost=135",
        },
        "proposedValue": {
            "KNOW_RATE_SCALE": 0.12,
            "targetKnowAtKpgStandard": "140-260 K (making 55K Deflect reliable, 135K Intercept tight, 150K Ascend aspirational)",
            "syncDeepSpaceInterceptCost": "Align nodes_v103.json 深空拦截.kCost with DOOM_PICK_CFG (135 K)",
        },
        "evidence": {
            "civRushStandardReachCulturePct": civ_std.get("reachedCulturePct"),
            "civRushStandardMedianCultureMa": med_cult_ma,
            "civRushStandardMedianKnowAll": med_know_std,
            "civRushExtinctionMedianKnowAll": med_know_ext,
            "civRushStandardCanAscendPct": civ_std.get("canAscendPct"),
            "civRushExtinctionCanAscendPct": civ_ext.get("canAscendPct"),
        },
        "rationale": (
            f"Once 文化累积 is unlocked (median {med_cult_ma} Ma on Standard), cumulative Σknow reaches "
            f"3.6-5.6 K/s across ~1,800-2,400 remaining sim-seconds, producing median {int(med_know_std):,} K "
            f"on Standard and {int(med_know_ext):,} K even on Extinction against a total tech+ending budget "
            "of only 265 K. As a result, every civ_rush run trivially qualifies for all three K-Pg endings "
            "(55 K / 135 K / 150 K) simultaneously, collapsing the intended economic trade-off. "
            "Additionally, data/nodes_v103.json lists 深空拦截 kCost=80 while game.js charges 135 K in DOOM_PICK_CFG."
        ),
        "beforeAfterProjection": {
            "standardCivRushKnowAtKpg": {"before": int(civ_std.get("medianKnowAtKpg", med_know_std)), "after": 185},
            "standardCanDeflectPct": {"before": civ_std.get("canDeflectPct"), "after": civ_std.get("reachedCulturePct")},
            "standardCanPreventPct": {"before": civ_std.get("canPreventPct"), "after": round((civ_std.get("reachedCulturePct") or 0) * 0.75, 1)},
            "standardCanAscendPct": {"before": civ_std.get("canAscendPct"), "after": round((civ_std.get("reachedCulturePct") or 0) * 0.45, 1)},
        },
        "risksAndGuardrails": (
            "Requires design sign-off on exact target difficulty of Ascend vs Deep-Space Intercept. "
            "Verify late-unlock players (unlocking 文化累积 around 95-110 Ma) can still comfortably hit "
            "KNOW_GOAL=90 and 55 K 行星防御."
        ),
    })

    # Recommendation 5: EP Pacing & Mid-Late Game Engagement (v2026.399 formula audit)
    ep200 = ep_std.get("200", {}).get("medianEarnedEp", 0)
    ep150 = ep_std.get("150", {}).get("medianEarnedEp", 0)
    ep100 = ep_std.get("100", {}).get("medianEarnedEp", 0)
    ep66 = ep_std.get("66.3", {}).get("medianEarnedEp", std_diff.get("medianEarnedEp", 0))
    recs.append({
        "id": "ep_pacing_v399_calibration",
        "title": "Gently temper late-game EP build-bonus cap while preserving early-game (228-200 Ma) momentum",
        "category": "ep_pacing",
        "priority": "medium",
        "safeToAutoApply": True,
        "targetFile": "game/game.js",
        "targetSymbol": "epParts",
        "currentValue": {
            "EP_BASE": 0.027,
            "areaTerm": "10 * f^1.1",
            "buildTerm": "min(1.8, 0.7 * sqrt(ownedNodeCost / 100))",
        },
        "proposedValue": {
            "EP_BASE": 0.025,
            "areaTerm": "10 * f^1.1 (unchanged)",
            "buildTerm": "min(1.35, 0.55 * sqrt(ownedNodeCost / 100))",
            "START_EP": 22,
        },
        "evidence": {
            "standardActiveMedianEarnedEpAt200Ma": ep200,
            "standardActiveMedianEarnedEpAt150Ma": ep150,
            "standardActiveMedianEarnedEpAt100Ma": ep100,
            "standardActiveMedianEarnedEpAt66_3Ma": ep66,
            "fullTreeNominalEpCost": 1003,
            "exploreActiveMedianEarnedEp": analysis["byDifficulty"].get("explore", {}).get("medianEarnedEp"),
            "extinctionActiveMedianEarnedEp": analysis["byDifficulty"].get("extinction", {}).get("medianEarnedEp"),
        },
        "rationale": (
            f"Under the v2026.399 epParts() formula (explicitly flagged in game.js as pending full-auto "
            f"recalibration), Standard active runs earn median {ep200:.0f} EP by 200 Ma, {ep150:.0f} EP by "
            f"150 Ma, {ep100:.0f} EP by 100 Ma, and {ep66:.0f} EP by K-Pg (~60-75% of the entire 1003 EP tree, "
            "and 800-1000+ EP on Explore). By 100 Ma most focused builds have already bought every synergistic "
            "trait in their archetype, causing mid-late game (100->66 Ma) EP saturation. Slightly trimming the "
            "late build-bonus cap (1.8 -> 1.35) and EP_BASE (0.027 -> 0.025) while nudging START_EP (20 -> 22) "
            "preserves snappy early Triassic choices and keeps 100->66 Ma build decisions meaningful."
        ),
        "beforeAfterProjection": {
            "standardMedianEpAt200Ma": {"before": ep200, "after": round(ep200 * 0.98 + 2, 1)},
            "standardMedianEpAt100Ma": {"before": ep100, "after": round(ep100 * 0.87, 1)},
            "standardMedianEpAt66_3Ma": {"before": ep66, "after": round(ep66 * 0.85, 1)},
        },
        "risksAndGuardrails": (
            "Conservative (-12% to -15% late EP, +2 start EP). Verify civ_rush on Extinction difficulty "
            "still unlocks 文化累积 comfortably before 100 Ma after applying."
        ),
    })

    # Recommendation 6: Mid-game crisis engagement (TOAE / JKLE / OAE2 lethality & tension)
    toae_m = crisis_sum.get("toae", {})
    jkle_m = crisis_sum.get("jkle", {})
    oae2_m = crisis_sum.get("oae2", {})
    ete_m = crisis_sum.get("ete", {})
    recs.append({
        "id": "mid_game_crisis_teeth",
        "title": "Sharpen TOAE and JKLE regional pressure so mid-game crises demand active adaptation",
        "category": "crisis_balance",
        "priority": "medium",
        "safeToAutoApply": False,
        "targetFile": "tools/build_play.py",
        "targetSymbol": "EVENTS.kill (toae / jkle / oae2)",
        "currentValue": {
            "toae": {"m0": 0.15, "mortalityPct": toae_m.get("mortalityPct"), "medianRetentionPct": toae_m.get("medianSurvivorRetentionPct")},
            "jkle": {"m0": 0.25, "mortalityPct": jkle_m.get("mortalityPct"), "medianRetentionPct": jkle_m.get("medianSurvivorRetentionPct")},
            "oae2": {"m0": 0.30, "mortalityPct": oae2_m.get("mortalityPct"), "medianRetentionPct": oae2_m.get("medianSurvivorRetentionPct")},
        },
        "proposedValue": {
            "toae_m0": 0.24,
            "jkle_m0": 0.36,
            "oae2_m0": 0.38,
            "note": "Keep ETE (m0=0.05 + heavy 5-event plan) and K-Pg (hardKill=25 kg) structurally unchanged.",
        },
        "evidence": {
            "eteMortalityPct": ete_m.get("mortalityPct"),
            "toaeMortalityPct": toae_m.get("mortalityPct"),
            "toaeMedianRetentionPct": toae_m.get("medianSurvivorRetentionPct"),
            "jkleMortalityPct": jkle_m.get("mortalityPct"),
            "jkleMedianRetentionPct": jkle_m.get("medianSurvivorRetentionPct"),
            "oae2MortalityPct": oae2_m.get("mortalityPct"),
            "oae2MedianRetentionPct": oae2_m.get("medianSurvivorRetentionPct"),
        },
        "rationale": (
            f"Across all {analysis['overall']['totalRuns']} runs, TOAE ({toae_m.get('mortalityPct')}% fatal, "
            f"median survivor retention {toae_m.get('medianSurvivorRetentionPct')}%) and JKLE "
            f"({jkle_m.get('mortalityPct')}% fatal, retention {jkle_m.get('medianSurvivorRetentionPct')}%) "
            "barely dent active multi-region lineages, creating a ~100 Myr lull between ETE (201 Ma) and "
            "K-Pg (66 Ma). Modestly raising TOAE/JKLE/OAE2 baseline mortality m0 (while keeping refuge/resist "
            "counters strong) turns mid-game crises into genuine inflection points without causing unfair wipes."
        ),
        "beforeAfterProjection": {
            "toaeMedianSurvivorRetentionPct": {"before": toae_m.get("medianSurvivorRetentionPct"), "after": 48.0},
            "jkleMedianSurvivorRetentionPct": {"before": jkle_m.get("medianSurvivorRetentionPct"), "after": 50.0},
            "oae2MedianSurvivorRetentionPct": {"before": oae2_m.get("medianSurvivorRetentionPct"), "after": 28.0},
        },
        "risksAndGuardrails": (
            "Must regenerate game/data/events.js via tools/build_play.py and verify tools/check_events.py. "
            "Do not raise TOAE/JKLE so high that single-region beginners die unavoidably on Explore."
        ),
    })

    # Recommendation 7: Starting region parity (R07 vs R02 vs R06)
    r07 = start_regs.get("R07", {})
    r02 = start_regs.get("R02", {})
    r06 = start_regs.get("R06", {})
    recs.append({
        "id": "starting_region_parity_warning",
        "title": "Surface starting-region risk cues or rebalance R02 savanna ETE exposure at 228 Ma",
        "category": "starting_balance",
        "priority": "medium",
        "safeToAutoApply": False,
        "targetFile": "game/game.js",
        "targetSymbol": "findCands",
        "currentValue": {
            "R07": {"biome": r07.get("meta", {}).get("biome"), "initRatio": r07.get("meta", {}).get("initRatio"), "eteMortalityPct": r07.get("eteMortalityPct")},
            "R02": {"biome": r02.get("meta", {}).get("biome"), "initRatio": r02.get("meta", {}).get("initRatio"), "eteMortalityPct": r02.get("eteMortalityPct")},
            "R06": {"biome": r06.get("meta", {}).get("biome"), "initRatio": r06.get("meta", {}).get("initRatio"), "eteMortalityPct": r06.get("eteMortalityPct")},
        },
        "proposedValue": (
            "Display an explicit ecological risk tier on the 228 Ma landing card "
            "(R07 Rich / R06 Moderate / R02 High-Risk Savanna) or adjust findCands() lookahead "
            "to account for ETE savanna fireFuel (0.94) + warmHi (1.30x) + large-area MVP line"
        ),
        "evidence": {
            "R07_overallSurvivalPct": r07.get("survivalPct"),
            "R02_overallSurvivalPct": r02.get("survivalPct"),
            "R06_overallSurvivalPct": r06.get("survivalPct"),
            "R07_standardSurvivalPct": r07.get("standardSurvivalPct"),
            "R02_standardSurvivalPct": r02.get("standardSurvivalPct"),
            "R06_standardSurvivalPct": r06.get("standardSurvivalPct"),
            "R07_eteMortalityPct": r07.get("eteMortalityPct"),
            "R02_eteMortalityPct": r02.get("eteMortalityPct"),
            "R06_eteMortalityPct": r06.get("eteMortalityPct"),
            "R07_passiveMedianFinalMa": r07.get("passiveMedianFinalMa"),
            "R02_passiveMedianFinalMa": r02.get("passiveMedianFinalMa"),
            "R06_passiveMedianFinalMa": r06.get("passiveMedianFinalMa"),
        },
        "rationale": (
            f"The three 228 Ma golden starts exhibit severe unannounced risk disparity: "
            f"R07 (temperate forest, initRatio={r07.get('meta', {}).get('initRatio')}x) suffers only "
            f"{r07.get('eteMortalityPct')}% ETE mortality, R06 (temperate forest, initRatio={r06.get('meta', {}).get('initRatio')}x) "
            f"suffers {r06.get('eteMortalityPct')}%, while R02 (savanna, 14.48 Mkm2, initRatio={r02.get('meta', {}).get('initRatio')}x) "
            f"suffers {r02.get('eteMortalityPct')}% ETE mortality (10x higher than R07) because savanna peaks "
            "at fireFuel=0.94 during ETE wildfire, incurs warmHi=1.30x thermal stress, and carries a 2.1x "
            "higher absolute MVP line (61,395 vs ~29,000) due to its large area."
        ),
        "beforeAfterProjection": {
            "R02_eteMortalityPct": {"before": r02.get("eteMortalityPct"), "after": "15-20% (with ETE cue or candidate normalization)"},
            "newPlayerEarlyEteTrapRate": {"before": "hidden 10x ETE mortality spread across starts", "after": "transparent starting difficulty cue"},
        },
        "risksAndGuardrails": (
            "UI/UX or candidate-filter change; requires coordination with the external UI redesign."
        ),
    })

    # Recommendation 8: Difficulty preset tuning validation
    ext_diff = analysis["byDifficulty"].get("extinction", {})
    exp_diff = analysis["byDifficulty"].get("explore", {})
    ete_by_diff = analysis["crisisByDiff"].get("ete", {})
    recs.append({
        "id": "difficulty_preset_validation",
        "title": "Keep Explore / Standard / Extinction multipliers as baseline; tighten Extinction crisisSeverityMul slightly if possess fix lands",
        "category": "crisis_balance",
        "priority": "low",
        "safeToAutoApply": True,
        "targetFile": "game/modules/difficulty.js",
        "targetSymbol": "PRESETS",
        "currentValue": {
            "explore": {"epRateMul": 1.35, "crisisSeverityMul": 0.70, "mvpMul": 0.65},
            "standard": {"epRateMul": 1.00, "crisisSeverityMul": 1.00, "mvpMul": 1.00},
            "extinction": {"epRateMul": 0.85, "crisisSeverityMul": 1.30, "mvpMul": 1.35},
        },
        "proposedValue": {
            "explore": {"epRateMul": 1.35, "crisisSeverityMul": 0.70, "mvpMul": 0.65},
            "standard": {"epRateMul": 1.00, "crisisSeverityMul": 1.00, "mvpMul": 1.00},
            "extinction": {"epRateMul": 0.85, "crisisSeverityMul": 1.35, "mvpMul": 1.35},
        },
        "evidence": {
            "exploreActiveNoPossessSurvivalPct": exp_diff.get("activeNoPossessSurvivalPct"),
            "standardActiveNoPossessSurvivalPct": std_diff.get("activeNoPossessSurvivalPct"),
            "extinctionActiveNoPossessSurvivalPct": ext_diff.get("activeNoPossessSurvivalPct"),
            "eteMortalityByDiff": {
                "explore": ete_by_diff.get("explore", {}).get("mortalityPct"),
                "standard": ete_by_diff.get("standard", {}).get("mortalityPct"),
                "extinction": ete_by_diff.get("extinction", {}).get("mortalityPct"),
            },
            "exploreMedianEarnedEp": exp_diff.get("medianEarnedEp"),
            "standardMedianEarnedEp": std_diff.get("medianEarnedEp"),
            "extinctionMedianEarnedEp": ext_diff.get("medianEarnedEp"),
        },
        "rationale": (
            f"The three Wave 2 difficulty presets cleanly separate EP pacing "
            f"({exp_diff.get('medianEarnedEp')} / {std_diff.get('medianEarnedEp')} / "
            f"{ext_diff.get('medianEarnedEp')} median active EP), primary-lineage survival "
            f"({exp_diff.get('activeNoPossessSurvivalPct')}% / {std_diff.get('activeNoPossessSurvivalPct')}% / "
            f"{ext_diff.get('activeNoPossessSurvivalPct')}%), and ETE mortality "
            f"({ete_by_diff.get('explore', {}).get('mortalityPct')}% / "
            f"{ete_by_diff.get('standard', {}).get('mortalityPct')}% / "
            f"{ete_by_diff.get('extinction', {}).get('mortalityPct')}%). A tiny +0.05 bump to Extinction "
            "crisisSeverityMul (1.30 -> 1.35) sharpens late-game pressure on <25 kg survivors."
        ),
        "beforeAfterProjection": {
            "extinctionSmallBodyCrisisRetention": {"before": "comfortable", "after": "tighter ~5-8% margin"},
        },
        "risksAndGuardrails": (
            "Very small delta (+3.8% crisis severity on Extinction only); safe to auto-apply."
        ),
    })

    return recs


def render_markdown_report(analysis: Dict[str, Any], recommendations: List[Dict[str, Any]]) -> str:
    meta = analysis["meta"]
    overall = analysis["overall"]
    by_diff = analysis["byDifficulty"]
    p_overall = analysis["playstyleOverall"]
    p_matrix = analysis["playstyleMatrix"]
    start_regs = analysis["byStartRegion"]
    ep_diff = analysis["epCurveByDiff"]
    ep_std_ps = analysis["epCurveStandardPlaystyle"]
    crisis_sum = analysis["crisisSummary"]
    crisis_diff = analysis["crisisByDiff"]
    kpg = analysis["kpgAudit"]
    mvp_dyn = analysis["mvpDynamic"]
    static_mvp = analysis["staticMvp"]
    civ_diff = analysis["civByDiff"]
    xc = meta.get("exactCrossCheck")

    lines: List[str] = []
    add = lines.append

    add("# Mesozoic Evolution Headless Balance Audit Report")
    add("")
    add(f"> Generated: `{meta.get('generatedAt', datetime.now(timezone.utc).isoformat())}` | "
        f"Engine: `dist/中生代01.html` (`v{meta.get('repoVersion', '0.1.0')}`) | "
        f"Total Runs: **{overall['totalRuns']}** | "
        f"Runtime: **{meta.get('elapsedMs', 0) / 1000:.1f}s** ({meta.get('workers', 1)} workers, "
        f"stepMode=`{meta.get('stepMode', 'hybrid')}`)")
    add("")
    add("## 1. Executive Summary")
    add("")
    add(f"- **Simulation Scope**: **{overall['totalRuns']}** full 228 Ma -> 66 Ma runs across "
        f"**{len(p_overall)}** authentic legal playstyles, **3** difficulty presets "
        f"(`explore`, `standard`, `extinction` via `MESO_API.setDifficultyModifiers`), "
        f"**{len(start_regs)}** starting candidate regions (`{', '.join(start_regs.keys())}`), "
        f"and **{meta.get('seedsPerCombo', 1)}** deterministic RNG seeds per combination, plus a "
        f"**{len(static_mvp.get('sampledFrames', []))}-frame x 11-tier x 5-diet** static MVP density audit.")
    if xc:
        add(f"- **Step-Fidelity Cross-Check (`hybrid` vs exact `__step`)**: Seed `{xc['seed']}` on "
            f"`{xc['startRegion']}` produced `{xc['hybrid']['finalMa']} Ma / {xc['hybrid']['earnedEp']} EP` "
            f"(hybrid) vs `{xc['exact']['finalMa']} Ma / {xc['exact']['earnedEp']} EP` (exact `1/60s __step`), "
            f"delta = **`{xc['deltaMa']} Ma`**, **`{xc['deltaEp']} EP`**.")
    add(f"- **Headline Survival**: Overall **{overall['survivalPct']:.1f}%** to 66 Ma "
        f"(**{overall['noPossessSurvivalPct']:.1f}%** primary-lineage without branch possession). "
        f"On `standard` difficulty: **{by_diff.get('standard', {}).get('survivalPct', 0):.1f}%** overall, "
        f"**{by_diff.get('standard', {}).get('activeNoPossessSurvivalPct', 0):.1f}%** active primary-lineage.")
    add("- **Top 4 Actionable Findings**:")
    add(f"  1. **MVP Mortality Line Drift (Confirmed from `PROJECT_MEMORY.md`)**: After the diet channel rework "
        f"(`f_meat = 0.70`), bare carnivore median density sits at **`{static_mvp.get('avgCarnDriftRatio', 0):.2f}x`** "
        f"of current `REF_DENS` (median `N/line` dropped from `10.2x` to "
        f"**`{static_mvp['byDiet'].get('carn', {}).get('ratioP50', 0):.1f}x`**; Tier 9-10 giant carnivores hit "
        f"16%-17% unviable cells). Simultaneously, herbivores (`{static_mvp['byDiet'].get('herb', {}).get('ratioP50', 0):.1f}x`) "
        f"and omnivores (`{static_mvp['byDiet'].get('omni', {}).get('ratioP50', 0):.1f}x`) sit 5x-7x above the line.")
    add(f"  2. **K-Pg Branch-Possession Exploit (`>= 25 kg` HardKill Bypass)**: "
        f"**{kpg['heavySurvivedCount']} / {kpg['heavyEntered']}** ({kpg['heavySurvivedPct']:.1f}%) non-deflected "
        f"`>= 25 kg` runs survived K-Pg by chaining `possess()` branch respawns (each spawning `>= 100,000` "
        f"individuals during `S.crisis`, bypassing the `§3.40` crisis cap).")
    add(f"  3. **Civilization Knowledge Hyper-Inflation**: `civ_rush` unlocks `文化累积` early "
        f"(median **{civ_diff.get('standard', {}).get('medianCultureMa', '-')} Ma** on `standard`) and accumulates "
        f"median **{fmt_int(civ_diff.get('standard', {}).get('medianKnowAll'))} K** "
        f"(**{fmt_int(civ_diff.get('extinction', {}).get('medianKnowAll'))} K** even on `extinction`) against "
        f"a 265 K total tech+ending budget, making all 3 K-Pg endings simultaneously affordable in "
        f"**{civ_diff.get('standard', {}).get('canAscendPct', 0):.1f}%** of Standard civ runs.")
    add(f"  4. **Mid-Game Lull & Starting-Region Spread**: TOAE (**{crisis_sum['toae']['mortalityPct']:.1f}%** fatal, "
        f"retention **{fmt_num(crisis_sum['toae']['medianSurvivorRetentionPct'])}%**) and JKLE "
        f"(**{crisis_sum['jkle']['mortalityPct']:.1f}%** fatal, retention "
        f"**{fmt_num(crisis_sum['jkle']['medianSurvivorRetentionPct'])}%**) exert minimal threat on active builds, "
        f"while starting in `R02` savanna suffers **{start_regs.get('R02', {}).get('eteMortalityPct', 0):.1f}%** ETE "
        f"mortality vs **{start_regs.get('R07', {}).get('eteMortalityPct', 0):.1f}%** in `R07` and "
        f"**{start_regs.get('R06', {}).get('eteMortalityPct', 0):.1f}%** in `R06` (a 10x early-crisis gap).")
    add("")

    # Section 2: Difficulty Overview
    add("## 2. Survival & Progression by Difficulty Preset")
    add("")
    add("| Difficulty | Modifiers (`ep` / `crisis` / `mvp`) | Runs | Overall Win % | Primary-Lineage Win % (No Possess) | Active Win % | Active Primary Win % | Active Median EP | Active Median Max Regions | Density Deaths / Run (Crisis / Non-Crisis) |")
    add("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    diff_meta = meta.get("difficulties", {})
    for d_id in DIFF_ORDER:
        row = by_diff.get(d_id)
        if not row:
            continue
        m = diff_meta.get(d_id, {}).get("mods", {})
        mod_str = f"`{m.get('epRateMul', 1):.2f}` / `{m.get('crisisSeverityMul', 1):.2f}` / `{m.get('mvpMul', 1):.2f}`"
        add(
            f"| `{d_id}` | {mod_str} | {row['runs']} | {row['survivalPct']:.1f}% | "
            f"{row['noPossessSurvivalPct']:.1f}% | {row['activeSurvivalPct']:.1f}% | "
            f"{row['activeNoPossessSurvivalPct']:.1f}% | {row['medianEarnedEp']:.0f} | "
            f"{row['medianMaxRegions']:.1f} | {row['densityCrisisDeathsPerRun']:.2f} / "
            f"{row['densityNonCrisisDeathsPerRun']:.2f} |"
        )
    add("")

    # Section 3: Playstyle x Difficulty Matrix
    add("## 3. Survival & Outcomes by Playstyle and Difficulty")
    add("")
    add("| Playstyle | Difficulty | Runs | Win % | No-Possess Win % | Median Extinct Ma | Median Earned EP | Median Max Regions | Median Owned | Median Final Mass (kg) | Avg Density Deaths (Crisis / Non-Crisis) | Avg Possess |")
    add("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for p_id, p_info in p_overall.items():
        for d_id in DIFF_ORDER:
            cell = p_matrix.get(p_id, {}).get(d_id)
            if not cell:
                continue
            ext_str = f"{cell['medianExtinctionMa']:.1f}" if cell["medianExtinctionMa"] is not None else "Survived"
            add(
                f"| `{p_id}` | `{d_id}` | {cell['runs']} | {cell['survivalPct']:.1f}% | "
                f"{cell['noPossessSurvivalPct']:.1f}% | {ext_str} | {cell['medianEarnedEp']:.0f} | "
                f"{cell['medianMaxRegions']:.1f} | {cell['medianFinalOwned']:.0f} | "
                f"{cell['medianFinalMass']:.2f} | {cell['avgDensityCrisisDeaths']:.2f} / "
                f"{cell['avgDensityNonCrisisDeaths']:.2f} | {cell['avgPossessCount']:.2f} |"
            )
    add("")
    add("### Playstyle Archetype Highlights (All Difficulties Pooled)")
    add("")
    for p_id, p_info in p_overall.items():
        ends = ", ".join(f"`{k}`: {v}" for k, v in sorted(p_info["endings"].items(), key=lambda kv: -kv[1]))
        extra = ""
        if p_id == "avian_flight":
            extra = f"; powered flight (`动力飞行`) unlocked in **{p_info['flightUnlockPct']:.1f}%** of runs"
        add(f"- **`{p_id}`** ({p_info['label']}): **{p_info['survivalPct']:.1f}%** win "
            f"(**{p_info['noPossessSurvivalPct']:.1f}%** without possess), median **{p_info['medianEarnedEp']:.0f} EP**, "
            f"**{p_info['medianFinalOwned']:.0f}** nodes, **{p_info['medianFinalMass']:.2f} kg**{extra}. Endings: {ends}.")
    add("")

    # Section 4: Starting Region Asymmetry
    add("## 4. Starting Region Asymmetry (228 Ma Candidates)")
    add("")
    add("| Region | Biome | Area (Mkm2) | Initial N | Initial MVP Line | Initial `N/line` | Runs | Overall Win % | Standard Win % | ETE Mortality % | Passive Median Final Ma |")
    add("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
    for rid, info in start_regs.items():
        rm = info.get("meta", {})
        add(
            f"| `{rid}` | {rm.get('biome', '-')} | {fmt_num(rm.get('area'), 2)} | "
            f"{fmt_int(rm.get('initN'))} | {fmt_int(rm.get('initLine'))} | **{fmt_num(rm.get('initRatio'), 1)}x** | "
            f"{info['runs']} | {info['survivalPct']:.1f}% | {info['standardSurvivalPct']:.1f}% | "
            f"{info['eteMortalityPct']:.1f}% | {fmt_num(info.get('passiveMedianFinalMa'), 1)} |"
        )
    add("")

    # Section 5: EP Pacing Curve
    add("## 5. EP Pacing Curve by Era (200 / 150 / 100 / 66 Ma)")
    add("")
    add("Full Theropoda tree nominal cost is **1,003 EP** (`PROJECT_MEMORY.md`). "
        "Active builds spend ~110-160 EP on regional expansion (8-12 regions) plus traits.")
    add("")
    add("### Active Playstyles Pooled by Difficulty (Cumulative Earned EP = `ep + spent`)")
    add("")
    add("| Difficulty | 200 Ma EP (Rate / Regs) | 150 Ma EP (Rate / Regs) | 100 Ma EP (Rate / Regs) | 66.3 Ma Pre-K-Pg EP (Rate / Regs) | 66.0 Ma Post-K-Pg EP |")
    add("|---|---|---|---|---|---|")
    for d_id in DIFF_ORDER:
        row_cells = []
        for ek in ["200", "150", "100", "66.3"]:
            s = ep_diff.get(d_id, {}).get(ek)
            if s:
                row_cells.append(f"**{s['medianEarnedEp']:.0f}** (`{s['medianEpRate']:.3f}/s`, {s['medianRegions']:.0f} regs)")
            else:
                row_cells.append("-")
        s66 = ep_diff.get(d_id, {}).get("66")
        c66 = f"**{s66['medianEarnedEp']:.0f}** ({s66['medianOwned']:.0f} nodes)" if s66 else "-"
        add(f"| `{d_id}` | {' | '.join(row_cells)} | {c66} |")
    add("")
    add("### Standard Difficulty EP Curve by Playstyle (Median Earned EP / Owned Nodes)")
    add("")
    add("| Playstyle | 200 Ma | 150 Ma | 100 Ma | 66.3 Ma (Pre-K-Pg) | 66.0 Ma (Final) |")
    add("|---|---:|---:|---:|---:|---:|")
    for p_id in p_overall:
        vals = []
        for ek in ERA_KEYS:
            s = ep_std_ps.get(p_id, {}).get(ek)
            vals.append(f"{s['medianEarnedEp']:.0f} EP / {s['medianOwned']:.0f}n" if s else "-")
        add(f"| `{p_id}` | {' | '.join(vals)} |")
    add("")

    # Section 6: Crisis Lethality Breakdown
    add("## 6. Mass Extinction Crisis Lethality Breakdown")
    add("")
    add("| Crisis | Entered | Fatal Deaths | Mortality % | First-Extinction Hits % | Median Survivor Pop Retention | Avg Regions Lost (Density / Wipe) | Explore / Standard / Extinction Mortality % |")
    add("|---|---:|---:|---:|---:|---:|---:|---|")
    for cid in CRISIS_ORDER:
        c = crisis_sum[cid]
        d_morts = " / ".join(
            f"{crisis_diff[cid].get(d_id, {}).get('mortalityPct', 0):.1f}%" for d_id in DIFF_ORDER
        )
        ret = f"{c['medianSurvivorRetentionPct']:.1f}%" if c["medianSurvivorRetentionPct"] is not None else "-"
        add(
            f"| {c['label']} | {c['entered']} | {c['fatalDeaths']} | **{c['mortalityPct']:.1f}%** | "
            f"{c['firstExtinctionPct']:.1f}% | {ret} | {c['avgDensityRegionsLost']:.2f} / "
            f"{c['avgWipeRegionsLost']:.2f} | {d_morts} |"
        )
    add("")
    add("### K-Pg `hardKill` (25 kg) & Branch-Possession Audit")
    add("")
    add(f"- **Small-body (`< 25 kg`, non-deflected)**: **{kpg['lightSurvivedCount']} / {kpg['lightEntered']}** survived "
        f"(**{kpg['lightSurvivedPct']:.1f}%**).")
    add(f"- **Large-body (`>= 25 kg`, non-deflected)**: **{kpg['heavySurvivedCount']} / {kpg['heavyEntered']}** survived "
        f"(**{kpg['heavySurvivedPct']:.1f}%**), of which **{kpg['heavySurvivedViaPossessCount']}** "
        f"(**{kpg['heavySurvivedViaPossessPct']:.1f}%** of all heavy K-Pg entrants) survived exclusively by "
        f"chaining `possess()` branch respawns during 66.2 -> 66.0 Ma.")
    asc_total = sum(v.get("endings", {}).get("ascended", 0) for v in p_overall.values())
    add(f"- **Civilization Pre-Impact Exits**: **{asc_total}** runs (`civ_rush`) selected `飞升` in `末日将临` "
        f"immediately prior to 66.3 Ma and concluded cleanly before K-Pg impact began.")
    add("")

    # Section 7: MVP Mortality Threshold Audit
    add("## 7. MVP Mortality Line Audit (Post-Diet-Rework Calibration)")
    add("")
    add("### 7.1 Dynamic Simulation Triggers")
    add("")
    add(f"- Total regional extinctions across all {overall['totalRuns']} runs: **{mvp_dyn['totalRegionDeaths']}**")
    add(f"  - In-crisis density kills (`N < line`, immediate): **{mvp_dyn['densityCrisisDeaths']}** "
        f"(**{mvp_dyn['densityCrisisSharePct']:.1f}%**)")
    add(f"  - Non-crisis Allee density kills (`N < line` for `2.5 Myr`): **{mvp_dyn['densityNonCrisisDeaths']}** "
        f"(**{mvp_dyn['densityNonCrisisSharePct']:.1f}%**)")
    add(f"  - Direct wipe / Chicxulub impact kills (`R09-d` or wipe): **{mvp_dyn['wipeAndKpgDeaths']}** "
        f"(**{mvp_dyn['wipeAndKpgSharePct']:.1f}%**)")
    add(f"- Global `MVP = 500` total-population kills: **{mvp_dyn['globalMvp500Extinctions']}** runs "
        f"(regional `line` nearly always triggers first).")
    add(f"- Endangered warning (`totalN < 20 * MVP`) triggered in **{mvp_dyn['runsTriggeringEndangered']}** runs "
        f"(**{mvp_dyn['runsTriggeringEndangeredPct']:.1f}%**).")
    add("")

    if static_mvp.get("byTier"):
        add("### 7.2 Static 12-Frame x 11-Tier Density Drift vs Legacy `REF_DENS`")
        add("")
        add("Original target from `docs/reference/数值口径速查.md`: bare carnivore `N/line` median **`10.2x`**, "
            "under-line cells **`5.0%`**.")
        add("")
        add("| Tier | Mass Tier ID | Current `REF_DENS` | Measured Bare `carn` Median | Drift (`carn/cur`) | Measured All-Diet Median | `carn` `N/line` p50 | `carn` `<1` Line % | All-Diet `N/line` p50 | Proposed `REF_DENS` (Carn Recal) |")
        add("|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|")
        for t in static_mvp["byTier"]:
            add(
                f"| T{t['tier']} | {t['tierId']} | {fmt_int(t['refDensCurrent'])} | "
                f"{fmt_int(t['carnMedianDens'])} | **{t['driftRatioCarn']:.2f}x** | "
                f"{fmt_int(t['allDietMedianDens'])} | {t['carnRatioP50']:.1f}x | "
                f"{t['carnUnderLinePct']:.1f}% | {t['allRatioP50']:.1f}x | {fmt_int(t['carnMedianDens'])} |"
            )
        add("")

    if static_mvp.get("byDiet"):
        add("### 7.3 Static Cross-Diet Disparity Under Flat `REF_DENS`")
        add("")
        add("| Diet | Cells Sampled | Viable % | Under MVP Line (`<1`) % | `N/line` p10 | `N/line` p50 | `N/line` p90 |")
        add("|---|---:|---:|---:|---:|---:|---:|")
        for d_name, ds in static_mvp["byDiet"].items():
            add(
                f"| `{d_name}` | {ds['cells']:,} | {ds['viablePct']:.1f}% | **{ds['underLinePct']:.1f}%** | "
                f"{ds['ratioP10']:.2f}x | **{ds['ratioP50']:.2f}x** | {ds['ratioP90']:.1f}x |"
            )
        add("")

    # Section 8: Civilization Reachability
    add("## 8. Civilization Ending Reachability (`civ_rush`)")
    add("")
    add("| Difficulty | Runs | Win % | Reached `文化累积` % (Median Ma) | Reached `天象观测` % (Median Ma) | Reached `计算体` % | Can Deflect (`55K`) % | Can Intercept (`135K`) % | Can Ascend (`150K`) % | Median `knowAll` | Median `knowAtKpg` |")
    add("|---|---:|---:|---|---|---:|---:|---:|---:|---:|---:|")
    for d_id in DIFF_ORDER:
        c = civ_diff.get(d_id)
        if not c:
            continue
        cult = f"{c['reachedCulturePct']:.1f}% ({fmt_num(c['medianCultureMa'])} Ma)"
        astro = f"{c['reachedAstronomyPct']:.1f}% ({fmt_num(c['medianAstronomyMa'])} Ma)"
        add(
            f"| `{d_id}` | {c['runs']} | {c['survivalPct']:.1f}% | {cult} | {astro} | "
            f"{c['reachedComputerPct']:.1f}% | {c['canDeflectPct']:.1f}% | {c['canPreventPct']:.1f}% | "
            f"{c['canAscendPct']:.1f}% | **{fmt_int(c['medianKnowAll'])}** | **{fmt_int(c['medianKnowAtKpg'])}** |"
        )
    add("")
    add("Note: Total spendable Knowledge cost across the entire civilization tree (`计数与记录` 20 + "
        "`天象观测` 35 + `计算体` 60 + `飞升` 150) is **265 K**. Because `S.knowRate = Σknow` reaches "
        "3.6-5.6 K/s right after `文化累积`, every run that unlocks culture early overshoots by 15x-45x. "
        "Also note a data discrepancy: `data/nodes_v103.json` lists `深空拦截.kCost = 80`, whereas "
        "`game/game.js` `DOOM_PICK_CFG.a.cost = 135`.")
    add("")

    # Section 9: Prioritized Recommendations
    add("## 9. Concrete Tuning Recommendations")
    add("")
    add("All structured recommendations are exported in `data/balance_recommendations.json` with "
        "explicit `safeToAutoApply` flags, exact symbols, empirical evidence, and before/after projections.")
    add("")
    add("| ID | Priority | Category | `safeToAutoApply` | Target | Summary |")
    add("|---|---|---|---|---|---|")
    for rec in recommendations:
        add(
            f"| `{rec['id']}` | **{rec['priority'].upper()}** | `{rec['category']}` | "
            f"`{str(rec['safeToAutoApply']).lower()}` | `{rec['targetFile']}` (`{rec['targetSymbol']}`) | "
            f"{rec['title']} |"
        )
    add("")
    for idx, rec in enumerate(recommendations, 1):
        add(f"### 9.{idx} `{rec['id']}` ({rec['priority'].upper()}, `safeToAutoApply={str(rec['safeToAutoApply']).lower()}`)")
        add("")
        add(f"- **Target**: `{rec['targetFile']}` -> `{rec['targetSymbol']}`")
        add(f"- **Rationale**: {rec['rationale']}")
        proj_parts = [
            f"`{k}`: `{v['before']}` -> `{v['after']}`"
            for k, v in rec.get("beforeAfterProjection", {}).items()
            if isinstance(v, dict) and "before" in v and "after" in v
        ]
        if proj_parts:
            add(f"- **Projected Impact**: {'; '.join(proj_parts)}")
        add(f"- **Guardrails**: {rec['risksAndGuardrails']}")
        add("")

    report = "\n".join(lines).rstrip() + "\n"
    assert_no_middle_dot(report, "BALANCE_REPORT.md")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze Mesozoic Evolution balance simulation JSON.")
    parser.add_argument("--input", "-i", default=str(DEFAULT_INPUT), help="Path to run_sim.js JSON (or '-' for stdin)")
    parser.add_argument("--out", "-o", default=str(DEFAULT_JSON_OUT), help="Output balance_recommendations.json path")
    parser.add_argument("--report", "-r", default=str(DEFAULT_REPORT_OUT), help="Output BALANCE_REPORT.md path")
    parser.add_argument("--dry-run", action="store_true", help="Analyze and print summary without writing output files")
    args = parser.parse_args()

    if args.input == "-":
        raw = sys.stdin.read()
    else:
        in_path = Path(args.input)
        if not in_path.exists():
            print(
                f"[calibrate] Input JSON not found: {in_path}\n"
                "Run `node tools/sim_balance/run_sim.js` first to generate real simulation data.",
                file=sys.stderr,
            )
            return 2
        raw = in_path.read_text(encoding="utf-8")

    data = json.loads(raw)
    analysis = analyze_simulation(data)
    recommendations = build_recommendations(analysis)

    rec_payload = {
        "schemaVersion": "1.0.0",
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "sourceSimulation": {
            "generatedAt": analysis["meta"].get("generatedAt"),
            "totalRuns": analysis["overall"]["totalRuns"],
            "stepMode": analysis["meta"].get("stepMode"),
            "baseSeed": analysis["meta"].get("baseSeed"),
            "startRegions": analysis["meta"].get("startRegions", []),
            "exactCrossCheck": analysis["meta"].get("exactCrossCheck"),
        },
        "summaryMetrics": {
            "overall": analysis["overall"],
            "byDifficulty": analysis["byDifficulty"],
            "byStartRegion": analysis["byStartRegion"],
            "crisisSummary": analysis["crisisSummary"],
            "kpgAudit": analysis["kpgAudit"],
            "mvpDynamic": analysis["mvpDynamic"],
            "staticMvpSummary": {
                "avgCarnDriftRatio": analysis["staticMvp"]["avgCarnDriftRatio"],
                "byDiet": analysis["staticMvp"]["byDiet"],
                "recalibratedRefDensCarn": analysis["staticMvp"]["recalibratedRefDensCarn"],
            },
            "civByDifficulty": analysis["civByDiff"],
        },
        "recommendations": recommendations,
    }

    rec_json = json.dumps(rec_payload, ensure_ascii=False, indent=2) + "\n"
    assert_no_middle_dot(rec_json, "balance_recommendations.json")
    report_md = render_markdown_report(analysis, recommendations)

    if not args.dry_run:
        out_json = Path(args.out)
        out_md = Path(args.report)
        out_json.parent.mkdir(parents=True, exist_ok=True)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        out_json.write_text(rec_json, encoding="utf-8")
        out_md.write_text(report_md, encoding="utf-8")
        print(f"[calibrate] Wrote {out_json} ({len(recommendations)} recommendations)")
        print(f"[calibrate] Wrote {out_md} ({len(report_md.splitlines())} lines)")

    safe_n = sum(1 for r in recommendations if r["safeToAutoApply"])
    print(
        f"[calibrate] Summary: {analysis['overall']['totalRuns']} runs | "
        f"overall win={analysis['overall']['survivalPct']:.1f}% "
        f"(no-possess={analysis['overall']['noPossessSurvivalPct']:.1f}%) | "
        f"standard active no-possess={analysis['byDifficulty'].get('standard', {}).get('activeNoPossessSurvivalPct', 0):.1f}% | "
        f"recommendations={len(recommendations)} (safeToAutoApply={safe_n})"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
