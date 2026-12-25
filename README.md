# astrophotography-prometheus-rules

Prometheus recording and alerting rules for an astrophotography setup, plus a small script for culling images. General dumping ground for rules without a specific home.

## Prometheus rules

Add the files to `rule_files` in the Prometheus configuration:

- [rules_computer.yml](prometheus/rules_computer.yml)
- [rules_equipment.yml](prometheus/rules_equipment.yml)
- [rules_guiding.yml](prometheus/rules_guiding.yml)
- [rules_imaging.yml](prometheus/rules_imaging.yml)
- [rules_night.yml](prometheus/rules_night.yml)
- [rules_watchdog.yml](prometheus/rules_watchdog.yml)
- [rules_weather.yml](prometheus/rules_weather.yml)

## Culling images

[cull.py](cull.py) walks the current directory and, per directory with `.fits` files named with `STARS_<n>` and `RMSAC_<x>`, asks for the minimum star count to keep. Images below it, or with RMSAC above the maximum, are moved to the reject directory with the relative directory structure preserved.

```shell
python cull.py --rejectdir DIR [--max_rmsac N]
```

`--max_rmsac` defaults to 1.0.
