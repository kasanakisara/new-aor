# 德国民族精神图标体检

统计口径：`common/ideas` 中 category = country，且定义在德国相关文件或带 GER_/AOR_GER 前缀的精神，共 **127** 个。

结论：**6** 个有专属图；**19** 个 sprite 名字根本不存在（游戏里空白）；**102** 个在用别的图顶替（德国自家 40 / 别国 35 / 原版通用 27）。


## A. 找不到图标定义（sprite 不存在 → 显示空白/默认图）（19）

| 精神 | 文件 | picture（当前写错的） | 建议改成 | 被谁给 |
|---|---|---|---|---|
| `An_unimportant_government` | GER.txt | `idea_An_unimportant_government` | generic_disjointed_gov | 开局剧本 |
| `Central_defense_force` | GER.txt | `idea_Central_defense_force` | generic_constitutional_guarantees | 开局剧本 |
| `GER_consumption_cooperatives` | WGR_civil_war_ideas.txt | `generic_production_effort` | generic_production_bonus | 国策 |
| `GER_economic_accounting_spirit` | WGR_civil_war_ideas.txt | `generic_industrial_effort` | generic_industrial_concern_1 | 国策 |
| `GER_everything_for_the_front_final_spirit` | WGR_civil_war_ideas.txt | `generic_military_industry` | generic_war_industrialist_eastern_european_2d | 国策 |
| `GER_everything_for_the_front_spirit` | WGR_civil_war_ideas.txt | `generic_military_industry` | generic_war_industrialist_eastern_european_2d | 国策 |
| `GER_gas_defence_spirit` | WGR_civil_war_ideas.txt | `generic_army_effort` | generic_army_europe_1 | 国策 |
| `GER_labour_discipline` | WGR_civil_war_ideas.txt | `generic_army_effort` | generic_army_europe_1 | 国策 |
| `GER_new_financial_system` | WGR_civil_war_ideas.txt | `generic_political_effort` | generic_political_support | 国策 |
| `GER_officer_training` | WGR_civil_war_ideas.txt | `generic_army_effort` | generic_army_europe_1 | 国策 |
| `GER_people_red_army_spirit` | WGR_civil_war_ideas.txt | `generic_army_effort` | generic_army_europe_1 | 国策 |
| `GER_prf_trust_idea` | AOR_GER_ideas.txt | `generic_industry` | generic_industrial_concern_1 | 决议 |
| `GER_regular_red_army` | WGR_civil_war_ideas.txt | `generic_army_effort` | generic_army_europe_1 | 国策 |
| `GER_seized_means_of_production_spirit` | WGR_civil_war_ideas.txt | `generic_communism_drift` | generic_communism_drift_bonus | 国策 |
| `GER_smashed_state_machine` | WGR_civil_war_ideas.txt | `generic_political_effort` | generic_political_support | 国策 |
| `GER_soviet_auxiliary_forces_spirit` | WGR_civil_war_ideas.txt | `generic_army_effort` | generic_army_europe_1 | 国策 |
| `GER_tightened_speech` | WGR_civil_war_ideas.txt | `generic_political_effort` | generic_political_support | 国策 |
| `GER_unified_front_commands` | WGR_civil_war_ideas.txt | `generic_army_effort` | generic_army_europe_1 | 国策 |
| `The_weight_of_defeat` | GER.txt | `idea_The_weight_of_defeat` | generic_morale_bonus | 开局剧本 |

## B. sprite 有但贴图文件缺失（0）

无。

## C. 没写 picture 字段（0）

无。

## D. picture 误写成 GFX_ 开头（0）

无。

## E. 占位：借德国自有其他精神的图（40）

| 精神 | 文件 | 当前借用的图 | 被谁给 |
|---|---|---|---|
| `GER_age_of_fracture_food_supply` | GER_starting_spirits.txt | GER_age_of_fracture |  |
| `GER_1919_social_stabilization` | GER_starting_spirits.txt | GER_lifelong_SPD | 国策 |
| `GER_lifelong_SPD_consolation` | GER_starting_spirits.txt | GER_lifelong_SPD |  |
| `GER_lifelong_SPD_government` | GER_starting_spirits.txt | GER_lifelong_SPD |  |
| `GER_reichstag_emergency_session` | GER_starting_spirits.txt | GER_lifelong_SPD |  |
| `GER_bound_eagle` | GER_starting_spirits.txt | GER_stab_in_the_back | 国策 |
| `GER_1919_transport_repair` | GER_starting_spirits.txt | GER_when_economy_dies | 国策 |
| `GER_1920_econ_dept_standardization_idea` | GER_starting_spirits.txt | GER_when_economy_dies | 脚本 |
| `GER_1920_economic_rigidity` | GER_starting_spirits.txt | GER_when_economy_dies | 脚本 |
| `GER_1920_economic_rigidity_plus` | GER_starting_spirits.txt | GER_when_economy_dies |  |
| `GER_1920_emergency_tax_policy` | GER_starting_spirits.txt | GER_when_economy_dies | 脚本 |
| `GER_1920_reshape_german_economy` | GER_starting_spirits.txt | GER_when_economy_dies | 国策 |
| `GER_1920_soc_commission_work_idea` | GER_starting_spirits.txt | GER_when_economy_dies | 脚本 |
| `GER_1920_tax_unification` | GER_starting_spirits.txt | GER_when_economy_dies | 国策 |
| `GER_1920_tax_unification_plus` | GER_starting_spirits.txt | GER_when_economy_dies |  |
| `GER_Versailles_reparations_shackles` | GER_starting_spirits.txt | GER_when_economy_dies | 国策 |
| `GER_Versailles_shackles` | GER_starting_spirits.txt | GER_when_economy_dies |  |
| `GER_when_economy_dies_demobilized` | GER_starting_spirits.txt | GER_when_economy_dies |  |
| `GER_when_economy_dies_recovering` | GER_starting_spirits.txt | GER_when_economy_dies |  |
| `GER_when_economy_dies_royal_property` | GER_starting_spirits.txt | GER_when_economy_dies |  |
| `AOR_GER_idea_synthetic_ammonia` | AOR_GER_ideas.txt | idea_ger_rebuild_the_nation |  |
| `AOR_GER_idea_trade` | AOR_GER_ideas.txt | idea_ger_rebuild_the_nation |  |
| `AOR_GER_idea_under_discussion` | AOR_GER_ideas.txt | idea_ger_rebuild_the_nation |  |
| `GER_fc_strike_tier_2` | GER_factory_council_ideas.txt | idea_ger_rebuild_the_nation |  |
| `GER_fc_strike_tier_3` | GER_factory_council_ideas.txt | idea_ger_rebuild_the_nation |  |
| `GER_soc_guard_a_effect_idea` | GER_socialization_decision_effects.txt | idea_ger_rebuild_the_nation | 脚本 |
| `GER_soc_guard_b_effect_idea` | GER_socialization_decision_effects.txt | idea_ger_rebuild_the_nation | 脚本 |
| `GER_soc_guard_c_effect_idea` | GER_socialization_decision_effects.txt | idea_ger_rebuild_the_nation | 脚本 |
| `GER_soc_oppose_effect_idea` | GER_socialization_decision_effects.txt | idea_ger_rebuild_the_nation | 决议 |
| `GER_soc_staff_effect_idea` | GER_socialization_decision_effects.txt | idea_ger_rebuild_the_nation | 决议 |
| `GER_soc_supervise_effect_idea` | GER_socialization_decision_effects.txt | idea_ger_rebuild_the_nation | 决议 |
| `GER_soc_trust_effect_idea` | GER_socialization_decision_effects.txt | idea_ger_rebuild_the_nation | 决议 |
| `GER_soc_workers_school_idea` | GER_socialization_decision_effects.txt | idea_ger_rebuild_the_nation | 决议/脚本 |
| `GER_socialization_industry_rewards_idea` | GER_socialization_rewards.txt | idea_ger_rebuild_the_nation | 脚本 |
| `GER_socialization_mass_strike_disruption` | GER_socialization_strike.txt | idea_ger_rebuild_the_nation | 决议 |
| `GER_socialization_reward_armaments_idea` | GER_socialization_rewards.txt | idea_ger_rebuild_the_nation |  |
| `GER_socialization_reward_light_industry_idea` | GER_socialization_rewards.txt | idea_ger_rebuild_the_nation |  |
| `GER_socialization_reward_metalworking_idea` | GER_socialization_rewards.txt | idea_ger_rebuild_the_nation |  |
| `GER_socialization_reward_power_idea` | GER_socialization_rewards.txt | idea_ger_rebuild_the_nation |  |
| `GER_socialization_reward_shipbuilding_idea` | GER_socialization_rewards.txt | idea_ger_rebuild_the_nation |  |

## F. 占位：借别国 / 原版专属图（35）

| 精神 | 文件 | 当前借用的图 | 被谁给 |
|---|---|---|---|
| `AOR_GER_idea_constitution` | AOR_GER_ideas.txt | AOR_Eric_new_002 (gfx\interface\goals\AOR_Eric_new_002.dds) |  |
| `AOR_GER_idea_Deutschland_army_0` | AOR_GER_ideas.txt | AOR_Eric_new_002 (gfx\interface\goals\AOR_Eric_new_002.dds) | 国策 |
| `AOR_GER_idea_Deutschland_army_1` | AOR_GER_ideas.txt | AOR_Eric_new_002 (gfx\interface\goals\AOR_Eric_new_002.dds) |  |
| `AOR_GER_idea_Deutschland_army_2` | AOR_GER_ideas.txt | AOR_Eric_new_002 (gfx\interface\goals\AOR_Eric_new_002.dds) |  |
| `AOR_GER_idea_Deutschland_army_3` | AOR_GER_ideas.txt | AOR_Eric_new_002 (gfx\interface\goals\AOR_Eric_new_002.dds) |  |
| `AOR_GER_idea_Deutschland_army_4` | AOR_GER_ideas.txt | AOR_Eric_new_002 (gfx\interface\goals\AOR_Eric_new_002.dds) |  |
| `AOR_GER_idea_Deutschland_army_5` | AOR_GER_ideas.txt | AOR_Eric_new_002 (gfx\interface\goals\AOR_Eric_new_002.dds) |  |
| `AOR_GER_idea_draft_constitution` | AOR_GER_ideas.txt | AOR_Eric_new_002 (gfx\interface\goals\AOR_Eric_new_002.dds) | 国策 |
| `AOR_GER_idea_Grassroots_mass_autonomous_organizations` | AOR_GER_ideas.txt | idea_can_defence_of_canada_regulations_democratic (gfx\interface\ideas\idea_can_defence_of_canada_regulations_democratic.dds) | 国策 |
| `AOR_GER_idea_army_strict_in_discipline` | AOR_GER_ideas.txt | idea_citizen_militia_1 (gfx\interface\ideas\idea_citizen_militia_1.dds) | 国策 |
| `AOR_GER_idea_general_staff` | AOR_GER_ideas.txt | idea_citizen_militia_1 (gfx\interface\ideas\idea_citizen_militia_1.dds) | 国策 |
| `AOR_GER_idea_officer_with_degree` | AOR_GER_ideas.txt | idea_citizen_militia_1 (gfx\interface\ideas\idea_citizen_militia_1.dds) |  |
| `AOR_GER_idea_restrict_discipline` | AOR_GER_ideas.txt | idea_citizen_militia_1 (gfx\interface\ideas\idea_citizen_militia_1.dds) |  |
| `AOR_GER_idea_talk_about_stratagems_on_paper` | AOR_GER_ideas.txt | idea_citizen_militia_1 (gfx\interface\ideas\idea_citizen_militia_1.dds) | 国策 |
| `GER_tarot_liebknecht_red_guard` | AOR_GER_ideas.txt | idea_citizen_militia_1 (gfx\interface\ideas\idea_citizen_militia_1.dds) | 脚本 |
| `GER_tarot_suit_swords_drill` | AOR_GER_ideas.txt | idea_citizen_militia_1 (gfx\interface\ideas\idea_citizen_militia_1.dds) | 脚本 |
| `AOR_GER_idea_directional_investment` | AOR_GER_ideas.txt | idea_ITA_battaglie_per_la_nascite (gfx\interface\ideas\idea_ITA_battaglie_per_la_nascite.dds) | 国策 |
| `AOR_GER_idea_Subsidized_birth` | AOR_GER_ideas.txt | idea_ITA_battaglie_per_la_nascite (gfx\interface\ideas\idea_ITA_battaglie_per_la_nascite.dds) | 国策 |
| `GER_tarot_braun_public_affairs` | AOR_GER_ideas.txt | idea_ITA_battaglie_per_la_nascite (gfx\interface\ideas\idea_ITA_battaglie_per_la_nascite.dds) | 脚本 |
| `AOR_GER_idea_Reduce_power_autonomous_1` | AOR_GER_ideas.txt | idea_ITA_devaluated_lira (gfx\interface\ideas\idea_ITA_devaluated_lira.dds) | 国策 |
| `AOR_GER_idea_Reduce_power_autonomous_2` | AOR_GER_ideas.txt | idea_ITA_devaluated_lira (gfx\interface\ideas\idea_ITA_devaluated_lira.dds) |  |
| `AOR_GER_idea_Strengthen_government_authority` | AOR_GER_ideas.txt | idea_new_economic_policy (gfx\interface\ideas\idea_new_economic_policy.dds) |  |
| `AOR_GER_idea_equal_between_Men_and_Women` | AOR_GER_ideas.txt | idea_SOV_fascist_womens_movement (gfx\interface\ideas\idea_SOV_fascist_womens_movement.dds) |  |
| `AOR_GER_idea_Women_right_of_vote` | AOR_GER_ideas.txt | idea_SOV_fascist_womens_movement (gfx\interface\ideas\idea_SOV_fascist_womens_movement.dds) | 国策 |
| `AOR_GER_idea_Integrate_Federal_Press` | AOR_GER_ideas.txt | idea_usa_magic (gfx\interface\ideas\idea_usa_magic.dds) |  |
| `AOR_GER_idea_National_Media_Commission` | AOR_GER_ideas.txt | idea_usa_magic (gfx\interface\ideas\idea_usa_magic.dds) | 国策 |
| `AOR_GER_versailles_reparations_civilian` | AOR_Entente.txt | Semi_colonial_economy (gfx\interface\ideas\Semi_colonial_economy.dds) | 国策 |
| `AOR_GER_versailles_reparations_military` | AOR_Entente.txt | Semi_colonial_economy (gfx\interface\ideas\Semi_colonial_economy.dds) | 国策 |
| `AOR_GER_idea_holy_national_defense_committee` | AOR_GER_ideas.txt | soviet_german_friendship (gfx\interface\ideas\soviet_german_friendship.dds) |  |
| `AOR_GER_idea_national_defense_committee` | AOR_GER_ideas.txt | soviet_german_friendship (gfx\interface\ideas\soviet_german_friendship.dds) | 国策 |
| `AOR_GER_idea_Disability_Rehabilitation_Committee` | AOR_GER_ideas.txt | spirit_idea_political_appointments (gfx\interface\officer_corp\spirits\spirit_idea_political_appointments.dds) | 国策 |
| `AOR_GER_idea_Deutschmark_depreciation` | AOR_GER_ideas.txt | spr_seize_the_gold_reserves (gfx\interface\ideas\spr_seize_the_gold_reserves.dds) | 国策 |
| `AOR_GER_idea_Eagle_flag` | AOR_GER_ideas.txt | triumphant_will (gfx\interface\ideas\triumphant_will.dds) | 国策 |
| `AOR_GER_versailles_reparations_entente` | AOR_Entente.txt | Unequal_trade (gfx\interface\ideas\Unequal_trade.dds) | 国策 |
| `AOR_GER_versailles_reparations_usa` | AOR_Entente.txt | Unequal_trade (gfx\interface\ideas\Unequal_trade.dds) | 国策 |

## G. 借原版通用图 generic_*（27）

| 精神 | 文件 | 当前借用的图 | 被谁给 |
|---|---|---|---|
| `AOR_GER_idea_Ideological_opposition` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_left_1` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_left_2` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_left_3` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_left_4` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_middle_1` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_middle_2` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_middle_3` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_middle_4` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_right_1` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_right_2` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_right_3` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `AOR_GER_idea_Ideological_opposition_right_4` | AOR_GER_ideas.txt | generic_democratic_drift_bonus |  |
| `GER_tarot_bernstein_pilot` | AOR_GER_ideas.txt | generic_goods_red_bonus | 脚本 |
| `GER_fc_strike_tier_1` | GER_factory_council_ideas.txt | generic_production_bonus | 决议 |
| `GER_tarot_daeumig_council` | AOR_GER_ideas.txt | generic_production_bonus | 脚本 |
| `GER_tarot_rmueller_strike_net` | AOR_GER_ideas.txt | generic_production_bonus | 脚本 |
| `GER_tarot_suit_pentacles_workshop` | AOR_GER_ideas.txt | generic_production_bonus | 脚本 |
| `AOR_GER_idea_civilians_right_to_education` | AOR_GER_ideas.txt | generic_research_bonus | 国策 |
| `AOR_GER_idea_social_security_system` | AOR_GER_ideas.txt | generic_research_bonus |  |
| `AOR_GER_idea_autonomous_goal` | AOR_GER_ideas.txt | idea_generic_flexible_foreign_policy2 | 国策 |
| `GER_tarot_hmueller_treaty_bonus` | AOR_GER_ideas.txt | idea_generic_foreign_capital | 脚本 |
| `AOR_GER_idea_Freedom_of_theory` | AOR_GER_ideas.txt | idea_generic_neutrality_drift_bonus | 国策 |
| `AOR_GER_idea_Berlin_NOT_support` | AOR_GER_ideas.txt | idea_generic_oppression | 国策 |
| `AOR_GER_idea_Berlin_support` | AOR_GER_ideas.txt | idea_generic_oppression | 国策 |
| `AOR_GER_idea_Integrated_Autonomous_Region` | AOR_GER_ideas.txt | idea_generic_oppression |  |
| `GER_revolutionary_security_bureau` | WGR_civil_war_ideas.txt | idea_generic_secret_police | 国策 |

## H. 真·专属图（6）

| 精神 | 文件 | 当前借用的图 | 被谁给 |
|---|---|---|---|
| `GER_1919_economic_stimulus` | GER_starting_spirits.txt | GER_1919_economic_stimulus | 国策 |
| `GER_age_of_fracture` | GER_starting_spirits.txt | GER_age_of_fracture | 初始 |
| `GER_lifelong_SPD` | GER_starting_spirits.txt | GER_lifelong_SPD | 初始 |
| `GER_stab_in_the_back` | GER_starting_spirits.txt | GER_stab_in_the_back | 初始 |
| `GER_state_within_a_state` | GER_starting_spirits.txt | GER_state_within_a_state | 初始 |
| `GER_when_economy_dies` | GER_starting_spirits.txt | GER_when_economy_dies | 初始 |
