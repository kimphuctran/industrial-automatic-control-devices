# Appendix D · A textile recommendation under review

The replay contains 17 synthetic rolls at two sites, one independent reference per roll and one observed swatch per roll. The incumbent uses an optical estimate. A candidate uses nominal mass per area, and a third advisory rule propagates measurement bounds, checks age and quality, then sends ambiguous cases to a finite review queue. The labels are retrospective and the queue has no simulated reviewer. The program writes no machine outputs.

```sh
python extension/industrial_ai.py --out results/industrial_ai
python extension/industrial_ai.py --review-budget 0 --out results/no_reviews
python extension/industrial_ai.py --max-age-ms 200 --out results/short_age
python -m unittest discover -s tests -p test_industrial_ai.py -v
```

Open `roll_audit.csv` and `summary.json`. Find A03: compute its density limits from 2.02 ± 0.02 g and 100 ± 1 cm². Explain why the complete interval crosses 200 g/m² even though the point estimate is 202. On the 15 eligible rolls the incumbent makes four errors and the candidate three. Site B changes from zero errors in five to two errors in five. The sample-level comparison fails its required site-by-site check. Of all 17 arrivals, the guarded adviser gives ten automatic recommendations, requests review on two, leaves three pending and marks two unavailable. One of the ten automatic recommendations disagrees with the roll-level reference.

For the zero-budget run compare the four outcome counts before calculating any accuracy figure. In the shorter-age run report both the new denominator and the revised site-specific outcomes. Next contrast this decision audit with the [existing three-conveyor condition-monitoring exercise](EDGE.md). A sample interval and a machine's local alarm threshold both have an intended scope. State what an external physical check would have to establish before using either at another site.

**Français.** Recalculer l'intervalle de masse surfacique du prélèvement A03. Comparer les erreurs sur les mêmes rouleaux admissibles dans chacun des deux ateliers. Indiquer séparément les décisions automatiques, revues demandées, dossiers en attente et données inutilisables.

**Nederlands.** Bereken het interval voor de massa per oppervlakte-eenheid van staal A03. Vergelijk de oude en de nieuwe beslissingen per vestiging op dezelfde rollen. Rapporteer ook hoeveel rollen wachten en hoeveel waarnemingen onbruikbaar zijn.

**Tiếng Việt.** Tính khoảng khối lượng trên một mét vuông của mẫu A03. So sánh hai phương pháp trên cùng các cuộn vải hợp lệ tại từng cơ sở. Báo cáo riêng số khuyến nghị tự động, số yêu cầu kiểm tra, số đang chờ và số không đủ dữ liệu.
