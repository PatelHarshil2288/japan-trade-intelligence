# Project Execution Report

Run ID: `20261216_170230`
Scope: full pipeline (analysis scripts 00–68, release package 72)
Overall result: **PASS**

Scripts run in dependency order. Script 68 is included before script 67 when the overview build is selected. Script 72 packages the completed dashboards after they build. Script 69 is started briefly for a loopback health check when script 67 runs, with `OPENAI_API_KEY` removed; no model request is sent.

The full project inspection, validation results, repairs and interpretation limits are in the [completion audit](71_project_completion_audit.md).

| Step | Result | Seconds | Log |
|---|---:|---:|---|
| `00_environment_check.py` | **PASS** | 11.6 | `../logs/project_runs/20261216_170230/00_environment_check.log` |
| `01_inspect_dataset.py` | **PASS** | 2.9 | `../logs/project_runs/20261216_170230/01_inspect_dataset.log` |
| `02_verify_dataset.py` | **PASS** | 21.3 | `../logs/project_runs/20261216_170230/02_verify_dataset.log` |
| `03_compare_data_integrity.py` | **PASS** | 171.5 | `../logs/project_runs/20261216_170230/03_compare_data_integrity.log` |
| `04_build_parquet_warehouse.py` | **PASS** | 3.2 | `../logs/project_runs/20261216_170230/04_build_parquet_warehouse.log` |
| `05_dataset_profiling.py` | **PASS** | 21.4 | `../logs/project_runs/20261216_170230/05_dataset_profiling.log` |
| `06_data_quality_checks.py` | **PASS** | 75.5 | `../logs/project_runs/20261216_170230/06_data_quality_checks.log` |
| `07_quantity_investigation.py` | **PASS** | 13.3 | `../logs/project_runs/20261216_170230/07_quantity_investigation.log` |
| `08_quantity_by_product.py` | **PASS** | 8.9 | `../logs/project_runs/20261216_170230/08_quantity_by_product.log` |
| `09_product_code_investigation.py` | **PASS** | 11.8 | `../logs/project_runs/20261216_170230/09_product_code_investigation.log` |
| `10_special_trade_categories.py` | **PASS** | 8.2 | `../logs/project_runs/20261216_170230/10_special_trade_categories.log` |
| `11_annual_trade_analysis.py` | **PASS** | 9.3 | `../logs/project_runs/20261216_170230/11_annual_trade_analysis.log` |
| `12_monthly_trade_analysis.py` | **PASS** | 7.7 | `../logs/project_runs/20261216_170230/12_monthly_trade_analysis.log` |
| `13_country_trade_analysis.py` | **PASS** | 14.8 | `../logs/project_runs/20261216_170230/13_country_trade_analysis.log` |
| `14_country_partner_evolution.py` | **PASS** | 11.2 | `../logs/project_runs/20261216_170230/14_country_partner_evolution.log` |
| `15_product_trade_analysis.py` | **PASS** | 36.0 | `../logs/project_runs/20261216_170230/15_product_trade_analysis.log` |
| `16_hs9_direction_audit.py` | **PASS** | 9.0 | `../logs/project_runs/20261216_170230/16_hs9_direction_audit.log` |
| `17_hs6_and_directional_hs9_analysis.py` | **PASS** | 36.7 | `../logs/project_runs/20261216_170230/17_hs6_and_directional_hs9_analysis.log` |
| `18_hs6_code_stability_audit.py` | **PASS** | 35.8 | `../logs/project_runs/20261216_170230/18_hs6_code_stability_audit.log` |
| `19_hs_revision_impact_analysis.py` | **PASS** | 7.4 | `../logs/project_runs/20261216_170230/19_hs_revision_impact_analysis.log` |
| `20_inspect_hs_reference_files.py` | **PASS** | 7.1 | `../logs/project_runs/20261216_170230/20_inspect_hs_reference_files.log` |
| `21_hs_concordance_structure_audit.py` | **PASS** | 4.8 | `../logs/project_runs/20261216_170230/21_hs_concordance_structure_audit.log` |
| `22_build_hs_concordance_database.py` | **PASS** | 29.2 | `../logs/project_runs/20261216_170230/22_build_hs_concordance_database.log` |
| `23_audit_hs_mapping_diagnostics.py` | **PASS** | 2.1 | `../logs/project_runs/20261216_170230/23_audit_hs_mapping_diagnostics.log` |
| `24_rebuild_hs_mapping_diagnostics.py` | **PASS** | 2.3 | `../logs/project_runs/20261216_170230/24_rebuild_hs_mapping_diagnostics.log` |
| `25_investigate_hs_mapping_anomalies.py` | **PASS** | 13.9 | `../logs/project_runs/20261216_170230/25_investigate_hs_mapping_anomalies.log` |
| `26_inspect_hs_classification_schema.py` | **PASS** | 1.7 | `../logs/project_runs/20261216_170230/26_inspect_hs_classification_schema.log` |
| `27_correct_hs_mapping_anomaly_investigation.py` | **PASS** | 3.8 | `../logs/project_runs/20261216_170230/27_correct_hs_mapping_anomaly_investigation.log` |
| `28_rebuild_hs_mapping_anomaly_summary.py` | **PASS** | 2.3 | `../logs/project_runs/20261216_170230/28_rebuild_hs_mapping_anomaly_summary.log` |
| `29_investigate_hs2017_high_degree_codes.py` | **PASS** | 2.0 | `../logs/project_runs/20261216_170230/29_investigate_hs2017_high_degree_codes.log` |
| `30_profile_hs2017_high_degree_code_links.py` | **PASS** | 1.9 | `../logs/project_runs/20261216_170230/30_profile_hs2017_high_degree_code_links.log` |
| `31_compare_hs2017_high_degree_link_sets.py` | **PASS** | 2.1 | `../logs/project_runs/20261216_170230/31_compare_hs2017_high_degree_link_sets.log` |
| `32_inspect_original_hs2017_hs2012_source.py` | **PASS** | 1.5 | `../logs/project_runs/20261216_170230/32_inspect_original_hs2017_hs2012_source.log` |
| `33_audit_ex_relationships.py` | **PASS** | 1.8 | `../logs/project_runs/20261216_170230/33_audit_ex_relationships.log` |
| `34_rank_cross_chapter_ex_codes.py` | **PASS** | 2.3 | `../logs/project_runs/20261216_170230/34_rank_cross_chapter_ex_codes.log` |
| `35_audit_top_cross_chapter_ex_relationships.py` | **PASS** | 2.0 | `../logs/project_runs/20261216_170230/35_audit_top_cross_chapter_ex_relationships.log` |
| `36_inspect_hs2017_ic_source_rows.py` | **PASS** | 10.6 | `../logs/project_runs/20261216_170230/36_inspect_hs2017_ic_source_rows.log` |
| `37_summarize_hs2017_ic_relationship_scope.py` | **PASS** | 1.9 | `../logs/project_runs/20261216_170230/37_summarize_hs2017_ic_relationship_scope.log` |
| `38_compare_hs2017_ic_mapping_sets.py` | **PASS** | 1.9 | `../logs/project_runs/20261216_170230/38_compare_hs2017_ic_mapping_sets.log` |
| `39_audit_hs2017_ic_shared_signatures.py` | **PASS** | 1.7 | `../logs/project_runs/20261216_170230/39_audit_hs2017_ic_shared_signatures.log` |
| `40_audit_shared_hs2017_ic_scope.py` | **PASS** | 1.8 | `../logs/project_runs/20261216_170230/40_audit_shared_hs2017_ic_scope.log` |
| `41_join_shared_mappings_hs2012_descriptions.py` | **PASS** | 1.8 | `../logs/project_runs/20261216_170230/41_join_shared_mappings_hs2012_descriptions.log` |
| `42_profile_shared_hs2012_chapters.py` | **PASS** | 1.9 | `../logs/project_runs/20261216_170230/42_profile_shared_hs2012_chapters.log` |
| `43_profile_shared_hs2012_product_descriptions.py` | **PASS** | 1.8 | `../logs/project_runs/20261216_170230/43_profile_shared_hs2012_product_descriptions.log` |
| `44_review_shared_hs2012_descriptions.py` | **PASS** | 1.8 | `../logs/project_runs/20261216_170230/44_review_shared_hs2012_descriptions.log` |
| `45_audit_original_shared_mapping_fields.py` | **PASS** | 1.8 | `../logs/project_runs/20261216_170230/45_audit_original_shared_mapping_fields.log` |
| `46_build_hs2012_scope_limitation_register.py` | **PASS** | 2.1 | `../logs/project_runs/20261216_170230/46_build_hs2012_scope_limitation_register.log` |
| `47_exploratory_hs2012_product_family_review.py` | **PASS** | 2.0 | `../logs/project_runs/20261216_170230/47_exploratory_hs2012_product_family_review.log` |
| `48_build_hs2012_manual_review_queue.py` | **PASS** | 1.8 | `../logs/project_runs/20261216_170230/48_build_hs2012_manual_review_queue.log` |
| `49_hs2012_chapter_review_profile.py` | **PASS** | 2.1 | `../logs/project_runs/20261216_170230/49_hs2012_chapter_review_profile.log` |
| `50_chapter85_manual_review_batch.py` | **PASS** | 2.1 | `../logs/project_runs/20261216_170230/50_chapter85_manual_review_batch.log` |
| `51_inspect_chapter85_unmatched_codes.py` | **PASS** | 1.8 | `../logs/project_runs/20261216_170230/51_inspect_chapter85_unmatched_codes.log` |
| `52_hs2017_semiconductor_trade_analysis.py` | **PASS** | 13.8 | `../logs/project_runs/20261216_170230/52_hs2017_semiconductor_trade_analysis.log` |
| `53_inspect_semiconductor_outputs.py` | **PASS** | 2.1 | `../logs/project_runs/20261216_170230/53_inspect_semiconductor_outputs.log` |
| `54_semiconductor_annual_balance_concentration.py` | **PASS** | 2.2 | `../logs/project_runs/20261216_170230/54_semiconductor_annual_balance_concentration.log` |
| `55_semiconductor_concentration_trends.py` | **PASS** | 2.0 | `../logs/project_runs/20261216_170230/55_semiconductor_concentration_trends.log` |
| `56_semiconductor_partner_value_changes.py` | **PASS** | 2.1 | `../logs/project_runs/20261216_170230/56_semiconductor_partner_value_changes.log` |
| `57_enrich_semiconductor_partner_changes.py` | **PASS** | 3.1 | `../logs/project_runs/20261216_170230/57_enrich_semiconductor_partner_changes.log` |
| `58_semiconductor_partner_shift_analysis.py` | **PASS** | 2.1 | `../logs/project_runs/20261216_170230/58_semiconductor_partner_shift_analysis.log` |
| `59_semiconductor_country_aggregate_shifts.py` | **PASS** | 2.1 | `../logs/project_runs/20261216_170230/59_semiconductor_country_aggregate_shifts.log` |
| `60_semiconductor_country_hs6_contribution.py` | **PASS** | 2.0 | `../logs/project_runs/20261216_170230/60_semiconductor_country_hs6_contribution.log` |
| `61_semiconductor_hs6_contribution_matrix.py` | **PASS** | 2.0 | `../logs/project_runs/20261216_170230/61_semiconductor_hs6_contribution_matrix.log` |
| `62_semiconductor_country_hs6_driver_ranking.py` | **PASS** | 2.2 | `../logs/project_runs/20261216_170230/62_semiconductor_country_hs6_driver_ranking.log` |
| `63_semiconductor_visualization_datasets.py` | **PASS** | 1.8 | `../logs/project_runs/20261216_170230/63_semiconductor_visualization_datasets.log` |
| `64_semiconductor_interactive_dashboard.py` | **PASS** | 4.4 | `../logs/project_runs/20261216_170230/64_semiconductor_interactive_dashboard.log` |
| `65_semiconductor_dashboard_qa.py` | **PASS** | 1.9 | `../logs/project_runs/20261216_170230/65_semiconductor_dashboard_qa.log` |
| `66_semiconductor_findings_report.py` | **PASS** | 1.8 | `../logs/project_runs/20261216_170230/66_semiconductor_findings_report.log` |
| `68_trade_anomaly_detection.py` | **PASS** | 10.9 | `../logs/project_runs/20261216_170230/68_trade_anomaly_detection.log` |
| `67_build_japan_trade_overview.py` | **PASS** | 2.4 | `../logs/project_runs/20261216_170230/67_build_japan_trade_overview.log` |
| `72_package_visual_release.py` | **PASS** | 3.7 | `../logs/project_runs/20261216_170230/72_package_visual_release.log` |
| `69_trade_insight_server.py (health check)` | **PASS** | 1.2 | `../logs/project_runs/20261216_170230/69_trade_insight_server_health.log` |

Generated dashboards:

- `japan_trade_overview_1988_2020.html` — historical overview
- `semiconductor_trade_dashboard_2017_2020.html` — semiconductor drilldown
