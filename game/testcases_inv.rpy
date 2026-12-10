# -*- coding: utf-8 -*-
# testcases_inv.rpy —— 勘验热点逻辑层测试套件（自动生成，勿手改）
#   生成器：tools/gen_investigation_tests.py
#   重生成：python tools/gen_investigation_tests.py
#
#   路线：直接调 investigation_hotspot_action（逻辑层），不走 UI 点击。
#   UI 点击机制已几何验证（0 重叠 / 120×120 居中 / hotspot_pos 公式）。

init -1 python:
    def _inv_probe_collect(site_id):
        """直接调用 investigation_hotspot_action 收集该现场全部可收集热点。"""
        reset_investigation(site_id)
        for hs in INVESTIGATION_SITES[site_id].get("hotspots", []):
            hs_type = hs.get("type", "H")
            if hs_type in ("H", "R"):
                if hs.get("revisit_only"):
                    continue
                investigation_hotspot_action(site_id, hs)
            elif hs_type == "ambient":
                if hs.get("locked") or hs.get("revisit_only"):
                    continue
                investigation_hotspot_action(site_id, hs)
        return True

testsuite global:
    before testcase:
        $ _test.transition_timeout = 0.05
        $ _test.timeout = 5.0
        if not screen "main_menu":
            run MainMenu(confirm=False)
    teardown:
        exit

# ---- 现场：arima_room（3 个热点） ----
testcase arima_room_collect:
    $ _inv_probe_collect("arima_room")
    assert eval "amb_phonograph" in ambient_seen["arima_room"]
    assert eval "amb_horsewall" in ambient_seen["arima_room"]
    assert eval "amb_hyp_call" in ambient_seen["arima_room"]

# ---- 现场：estate_chapel（5 个热点） ----
testcase estate_chapel_collect:
    $ _inv_probe_collect("estate_chapel")
    assert eval "amb_chap_cross" in ambient_seen["estate_chapel"]
    assert eval "amb_chap_maria" in ambient_seen["estate_chapel"]
    assert eval "amb_chap_organ" in ambient_seen["estate_chapel"]
    assert eval "amb_chap_pews" in ambient_seen["estate_chapel"]
    assert eval "amb_chap_window" in ambient_seen["estate_chapel"]

# ---- 现场：estate_corridor（4 个热点） ----
testcase estate_corridor_collect:
    $ _inv_probe_collect("estate_corridor")
    assert eval "amb_cor_door_plates" in ambient_seen["estate_corridor"]
    assert eval "amb_cor_runner" in ambient_seen["estate_corridor"]
    assert eval "amb_cor_window" in ambient_seen["estate_corridor"]
    assert eval "amb_cor_hisae" in ambient_seen["estate_corridor"]

# ---- 现场：estate_hall（4 个热点） ----
testcase estate_hall_collect:
    $ _inv_probe_collect("estate_hall")
    assert eval "amb_hall_stairs" in ambient_seen["estate_hall"]
    assert eval "amb_hall_door_back" in ambient_seen["estate_hall"]
    assert eval "amb_hall_clock" in ambient_seen["estate_hall"]
    assert eval "amb_hall_umbrella" in ambient_seen["estate_hall"]

# ---- 现场：greenhouse（5 个热点） ----
testcase greenhouse_collect:
    $ _inv_probe_collect("greenhouse")
    assert eval "gh_glass" in ambient_seen["greenhouse"]
    assert eval "gh_frame" in ambient_seen["greenhouse"]
    assert eval "gh_planter" in ambient_seen["greenhouse"]
    assert eval "gh_pots" in ambient_seen["greenhouse"]
    assert eval "amb_hyp_lily" in ambient_seen["greenhouse"]

# ---- 现场：hellgate（7 个热点） ----
testcase hellgate_collect:
    $ _inv_probe_collect("hellgate")
    assert eval "H16" in investigation_collected["hellgate"]
    assert eval "H18" in investigation_collected["hellgate"]
    assert eval "H19" in investigation_collected["hellgate"]
    assert eval "amb_lamp" in ambient_seen["hellgate"]
    assert eval "amb_hyp_deathtime" in ambient_seen["hellgate"]
    assert eval "amb_gate_lock" in ambient_seen["hellgate"]
    assert eval "H16" in investigation_collected["hellgate"]
    assert eval "H18" in investigation_collected["hellgate"]
    assert eval "H19" in investigation_collected["hellgate"]

# ---- 现场：hisae_room（7 个热点） ----
testcase hisae_room_collect:
    $ _inv_probe_collect("hisae_room")
    assert eval "H12" in investigation_collected["hisae_room"]
    assert eval "H30" in investigation_collected["hisae_room"]
    assert eval "H48" in investigation_collected["hisae_room"]
    assert eval "H49" in investigation_collected["hisae_room"]
    assert eval "amb_lowtable" in ambient_seen["hisae_room"]
    assert eval "amb_servant_corner" in ambient_seen["hisae_room"]
    assert eval "amb_hyp_record" in ambient_seen["hisae_room"]
    assert eval "H12" in investigation_collected["hisae_room"]
    assert eval "H30" in investigation_collected["hisae_room"]
    assert eval "H48" in investigation_collected["hisae_room"]
    assert eval "H49" in investigation_collected["hisae_room"]

# ---- 现场：ito_room（4 个热点） ----
testcase ito_room_collect:
    $ _inv_probe_collect("ito_room")
    assert eval "H29" in investigation_collected["ito_room"]
    assert eval "amb_desk" in ambient_seen["ito_room"]
    assert eval "amb_furniture" in ambient_seen["ito_room"]
    assert eval "amb_hyp_samehand" in ambient_seen["ito_room"]
    assert eval "H29" in investigation_collected["ito_room"]

# ---- 现场：lake_boat（5 个热点） ----
testcase lake_boat_collect:
    $ _inv_probe_collect("lake_boat")
    assert eval "lb_bodies" in ambient_seen["lake_boat"]
    assert eval "lb_peony" in ambient_seen["lake_boat"]
    assert eval "lb_blood" in ambient_seen["lake_boat"]
    assert eval "lb_mark" in ambient_seen["lake_boat"]
    assert eval "amb_hyp_drift" in ambient_seen["lake_boat"]

# ---- 现场：makkato_room（6 个热点） ----
testcase makkato_room_collect:
    $ _inv_probe_collect("makkato_room")
    assert eval "R08" in investigation_collected["makkato_room"]
    assert eval "mk_head" in ambient_seen["makkato_room"]
    assert eval "mk_body" in ambient_seen["makkato_room"]
    assert eval "mk_gramo" in ambient_seen["makkato_room"]
    assert eval "mk_door" in ambient_seen["makkato_room"]
    assert eval "amb_hyp_unlocked" in ambient_seen["makkato_room"]

# ---- 现场：ossuary（7 个热点） ----
testcase ossuary_collect:
    $ _inv_probe_collect("ossuary")
    assert eval "obs_head" in ambient_seen["ossuary"]
    assert eval "obs_body" in ambient_seen["ossuary"]
    assert eval "obs_hands" in ambient_seen["ossuary"]
    assert eval "obs_coffin" in ambient_seen["ossuary"]
    assert eval "obs_candle" in ambient_seen["ossuary"]
    assert eval "amb_hyp_cold" in ambient_seen["ossuary"]

# ---- 现场：raven_tower（5 个热点） ----
testcase raven_tower_collect:
    $ _inv_probe_collect("raven_tower")
    assert eval "rt_empty" in ambient_seen["raven_tower"]
    assert eval "rt_gate" in ambient_seen["raven_tower"]
    assert eval "rt_bones" in ambient_seen["raven_tower"]
    assert eval "rt_cells" in ambient_seen["raven_tower"]
    assert eval "amb_hyp_self" in ambient_seen["raven_tower"]

# ---- 现场：rose_pergola（5 个热点） ----
testcase rose_pergola_collect:
    $ _inv_probe_collect("rose_pergola")
    assert eval "rp_vines" in ambient_seen["rose_pergola"]
    assert eval "rp_fountain" in ambient_seen["rose_pergola"]
    assert eval "rp_angel" in ambient_seen["rose_pergola"]
    assert eval "rp_path" in ambient_seen["rose_pergola"]
    assert eval "amb_hyp_plan" in ambient_seen["rose_pergola"]

# ---- 现场：storage（6 个热点） ----
testcase storage_collect:
    $ _inv_probe_collect("storage")
    assert eval "H36" in investigation_collected["storage"]
    assert eval "amb_pool" in ambient_seen["storage"]
    assert eval "amb_shelf" in ambient_seen["storage"]
    assert eval "amb_hooks" in ambient_seen["storage"]
    assert eval "amb_hyp_stair" in ambient_seen["storage"]
    assert eval "H36" in investigation_collected["storage"]
