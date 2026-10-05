from discovery import find_exports, latest_per_season, latest_export

SOURCE = "/Users/milenadavudova/Documents/CHiP-D Data Repository/Tier 1/Staging/Data Archive/Qualtrics"

exports, skipped = find_exports(SOURCE)
print(f"{len(exports)} exports recognised\n")

for season, export in latest_per_season(exports, "clinical_enrolment").items():
    print(f"S{season}  {export.exported_at:%Y-%m-%d %H:%M}  "
          f"{export.path.parent.name}/{export.path.name}")

print("\nSkipped:")
for path in skipped:
    print(f"  {path.parent.name}/{path.name}")

for survey in ("enrolment", "clinical_enrolment", "clinical_screening"):
    export = latest_export(exports, survey)
    if export:
        print(f"{survey:<20} {export.exported_at:%Y-%m-%d %H:%M}  {export.path.name}")
    else:
        print(f"{survey:<20} no export found")