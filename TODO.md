# TODO

Shipped work is kept as a historical record with branch and test notes;
open items are in "Still open" at the bottom.

## Shipped

### v0.1.0 — first usable release

Locked in [DESIGN.md](DESIGN.md). Order matters; each step should be
landable on its own.

1. **Repo scaffolding** — `custom_components/purpleair_local/` with empty
   `manifest.json`, `const.py`, package init. `hacs.json` at root.
   GitHub Actions for hassfest + HACS validate + pytest.
   _Partially done: package skeleton, `manifest.json`, `const.py`, `hacs.json`,
   `pyproject.toml`, and `tests/` are in. GitHub Actions still TODO._
2. **`api.py`** — async aiohttp client around `GET /json`. Timeouts,
   single retry, surface `PurpleAirError` subclasses for caller.
   _Done on `feature/api-client`: 9 unit tests + live smoke against both
   real sensors green._
3. **`models.py` + parser** — `SensorReading` dataclass. Parser tolerates
   both `pm2.5_aqi` (dot) and `pm2_5_aqi` (underscore), `place=inside/outside`
   vs `indoor/outdoor`, and any missing field. Unit tests against the
   redacted indoor + outdoor fixtures.
   _Done on `feature/api-client`: 31 unit tests (fixture-driven + synthetic
   quirks) + live smoke through api → parser against both real sensors green._
4. **`aqi.py`** — pure functions for EPA (Barkjohn 2021), AQandU, LRAPA
   corrections, plus the EPA 24-hour PM2.5 → AQI breakpoint table.
   Unit-tested against published worked examples.
   _Done on `feature/api-client`: 44 unit tests covering correction math,
   all 2024-revised band boundaries, truncation, extrapolation above 500,
   category labels, and None propagation. Live smoke through api → parser
   → AQI against both real sensors green._
5. **`coordinator.py`** — `DataUpdateCoordinator` per sensor IP, 120 s
   default, configurable.
   _Done on `feature/coordinator`: 8 unit tests (happy path, all three
   client error types, malformed payload, default/override scan interval,
   transient-failure recovery) + live smoke through coordinator against
   both real sensors green. Bumped `hacs.json` minimum HA to 2024.10
   because `config_entry=` kwarg on DataUpdateCoordinator was added then._
6. **`config_flow.py`** — user step: host, validate, derive name from
   `place` + MAC suffix, unique-id = `SensorId`.
   _Done on `feature/coordinator`: single user step, normalizes host
   (strips scheme/trailing slash/whitespace), maps client errors to
   `cannot_connect` / `invalid_response`, derives title "Indoor e7fc"
   from place + last-4 of MAC. Re-running the flow with the same
   SensorId updates host in place (DHCP-change recovery). 17 unit
   tests + minimal __init__.py setup stubs. Test infra switched off
   `pip install -e .` because the PEP 660 path-hook shim breaks HA's
   integration loader on Python 3.14; test deps now live in
   `requirements_test.txt`._
7. **Options flow** — host (with SensorId guard), poll interval,
   AQI corrections to enable, channel-disagreement thresholds.
   _Done on `feature/coordinator`: single-step options form with all four
   fields, host validated against the entry's unique SensorId on change
   (refuses to silently rebind to a different physical sensor),
   pre-filled with current values or hard-coded defaults. 10 unit
   tests + reload-on-options-change listener wired in __init__.py._
8. **`sensor.py`** — PM mass, AQI (raw + EPA default, AQandU/LRAPA
   optional), particle counts (disabled by default), environment,
   diagnostics. Skip entities whose source field is absent.
   _Done on `feature/sensor-entities`: full entity catalog with primary +
   per-channel variants (dual only), conditional environment, diagnostic
   category. __init__.py now builds the coordinator, runs first-refresh
   (ConfigEntryNotReady on failure), stores in hass.data, forwards to
   sensor platform. 18 unit tests + live smoke through coordinator +
   build_entities against both real sensors (20 entities single / 30
   dual, all populated)._
9. **`binary_sensor.py`** — `online`, `channel_disagreement` (only if
   both channels present).
   _Done on `feature/binary-sensors`: two entities (online =
   connectivity class; channel_disagreement = problem class, dual-only,
   thresholds from options). Refactored shared base entity out of
   sensor.py into entity.py so the new platform doesn't import from a
   sibling. 15 unit tests + live smoke against both real sensors green._
10. **`diagnostics.py`** — redacted dump for bug reports.
    _Done on `feature/diagnostics`: includes config entry + coordinator
    health + last raw /json payload, with host / SensorId / lat / lon /
    ssid / Geo all redacted. Coordinator now stashes `last_raw_payload`
    so the download captures real firmware quirks for bug reports. 5
    diagnostics tests + 1 new coordinator test._
11. **`strings.json` + `translations/en.json`** — config/options flow
    labels and errors.
    _Done on `feature/translations-review`: audited strings vs code,
    confirmed no drift, added 3 regression tests (en mirrors strings;
    every `errors["base"]` key in config_flow.py has a string; the
    `already_configured` abort has one). Entity-name translations
    deferred — entities use `_attr_name` directly, which is fine for
    English-only v0.1._
12. **Manual smoke test** against both real sensors, documented.
    _In progress on `feature/ha-dev-docker`: `docker-compose.yml` + Makefile
    targets (`ha-up` / `ha-down` / `ha-logs` / `ha-restart` / `ha-reset`)
    spin up HA in a container with `custom_components/purpleair_local/`
    bind-mounted. `.dev/configuration.yaml.example` seeded with
    `default_config:` + debug logging for our domain. Container booted
    cleanly (HA 2026.5.2, no import errors). User onboards
    at <http://localhost:8123> then adds the integration from Settings →
    Devices & Services; the actual click-through smoke test is the user's
    to perform and document in this README section._
13. **Tag `v0.1.0`** and cut a HACS release.

### v0.1.1 — AQI category & colour attributes

- **AQI category + color as entity attributes** — add
  `extra_state_attributes` on each `_AqiEntity` exposing `category`
  (`good` / `moderate` / `unhealthy_for_sensitive_groups` /
  `unhealthy` / `very_unhealthy` / `hazardous`) and `category_color`
  (the official EPA hex: `#00e400` / `#ffff00` / `#ff7e00` /
  `#ff0000` / `#8f3f97` / `#7e0023`). Lets dashboard cards
  (Mushroom, button-card, the built-in Tile card via templates)
  color icons by air quality with one line of card config. Optional
  side: surface the sensor's own `p25aqic` RGB string as
  `device_color` (uses pre-2024 EPA breakpoints, same caveat as the
  on-device AQI value). Ship as v0.1.1.

  _Shipped 2026-05-18._

### v0.2.0 — live (`?live=true`) entities

- **Live (`?live=true`) entities** — requested in
  [#7](https://github.com/jpettitt/purpleair-local/issues/7) for an MVHR
  smoke-shutdown automation.
  _Done on `issue-7-live-entities`: additive rather than a mode switch —
  a second coordinator on `?live=true` feeds `_live`-suffixed PM / AQI /
  particle entities alongside the averaged ones, primary channel only,
  no environment or diagnostic twins. Options flow gains a toggle and a
  separate live interval (default 15 s, same 15 s floor). Averaged
  unique_ids pinned by a regression test so history can't be orphaned.
  Diagnostics dumps both coordinators. 16 new tests (234 total).
  Endpoint cadence measured on the real dual-laser unit — see the "Live
  entities" section in DESIGN.md for why 15 s and not 10 s._

- **PA-II live block window** — live requests stalled for up to 36 s on
  some sensors while averaged polls stayed fast.
  _Done on `issue-7-pa2-live-stalls` and `issue-7-block-window-root-cause`:
  `?live=true` blocks behind the sensor's once-per-cycle outbound HTTPS —
  the PurpleAir upload plus one per configured Data Processor. Root cause
  demonstrated both ways: firewalling a healthy sensor's egress with a
  DROP rule induced 15 s stalls, and a unit here reproduced it naturally
  via a dead Weather Underground Data Processor (`response: -11`),
  fixed by removing that target on the PurpleAir site. Integration no
  longer retries live requests into the same stall and tolerates brief
  failure runs (grace period always >60 s). See "The PA-II live block
  window" in DESIGN.md._
- Shipped as `v0.2.0b1` → `v0.2.0b2` → **`v0.2.0`** (2026-09-06). The
  betas were pre-releases so `v0.1.1` stayed "Latest" until the stable
  tag.

### v0.3.0 — extended EPA correction

- **5-piece extended EPA correction** — the piecewise formula AirNow
  Fire and Smoke Map uses; better than simple Barkjohn above
  ~250 µg/m³.
  _Done on `issue-15-epa-extended`: added as `epa_extended`, an
  additional option that leaves `epa` untouched. Formula reported by
  @TriskelionTech on
  [#15](https://github.com/jpettitt/purpleair-local/issues/15). 45 new
  tests including continuity at all four piece boundaries, agreement
  with a literal transcription of the published algebra, and a
  regression guard for the `^`-vs-`**` operator bug in the reported
  snippet (`10^-4` is XOR in Python, and `float ^ int` raises).
  Mutation-checked: coefficient typos, inverted blend weights, shifted
  boundaries and a mis-wired entity are all caught._

  _Fixed after `v0.3.0b1` on `issue-15-extended-uses-atm`: the beta fed
  the formula `pm2_5_cf_1`. The five-piece form is the **ATM** variant —
  @TriskelionTech spotted it and was right. Its coefficients are the
  CF=1 ones scaled by the Plantower's ⅔ ATM ratio (`0.69 × ⅔ = 0.46`,
  breakpoint `343 × ⅔ = 229`), so the piecewise structure exists only to
  undo that scaling and CF=1 input put every breakpoint in the wrong
  place — ~80 % high in smoke, exact in clean air. 28 new tests pin the
  equivalence to the published CF=1 two-piece form. See "Why the
  extended correction takes ATM" in DESIGN.md._
- Shipped as `v0.3.0b1` → `v0.3.0b2` → `v0.3.0b3` → **`v0.3.0`**
  (2026-12-18).

## Before releasing v0.3.0 final

- Remove the beta callout at the top of "What it provides" in
  [README.md](README.md) once v0.3.0 ships as a normal release — it
  points users at HACS _Show beta versions_, which is wrong the moment
  the stable tag exists.
  _Done on `release/v0.3.0`: callout removed; the minimum Home
  Assistant version it stated moved to "Install"._

## Before releasing v0.4.0 final

- Remove the beta callout at the top of "What it provides" in
  [README.md](README.md).
  _Done on `release/v0.4.0`._
- Check if a `to: "off"` state trigger fires when `Live online` starts
  as `off` at Home Assistant startup, and document the result in
  "Alert on a live-feed outage".
  _Done on `release/v0.4.0`: it does not fire. The README example now
  has a `homeassistant` start trigger with a state condition. Tested in
  the Docker testbed on Home Assistant 2026.12.2: two starts with a
  failed feed gave one alert each, a start with a working feed gave
  none, and an outage after startup gave one._

## Still open

- **Design follow-ups from the October 2026 review**, each needing a
  decision before code:
  - The device name ignores the entry title ("PurpleAir 0002", not
    "Outdoor 0002"), so README's `sensor.outdoor_0119_*` examples don't
    match a fresh install's entity_ids.
  - Options that remove entities (live off, a correction deselected)
    leave them in the registry as `unavailable` until deleted by hand.
  - The live primary's lower-channel fallback uses live A/B samples
    while `channel_disagreement` uses averaged data, so the two can
    disagree.
  - Particle-count entity_ids slugify "μm" to "mm" (`…_particles_0_3mm`).
- **Settle the AQandU / LRAPA input** (cf_1 vs ATM). The sources
  conflict; asked on the PurpleAir forum in October 2026. If ATM is
  confirmed, add ATM variants as new options rather than switching in
  place. See "AQI correction formulas" in DESIGN.md.
- **Live-feed health diagnostics**
  ([#24](https://github.com/jpettitt/purpleair-local/issues/24)).
  _Done on `issue-24-live-health`: `Live online` binary sensor and
  `Last live fetch` timestamp (disabled by default), created only with
  live entities enabled. 7 new tests cover failed startup, unchanged
  readings, cached readings, outage, recovery and live disabled. A
  notification blueprint was not added; README has an example
  automation. See "The PA-II live block window" in DESIGN.md._
  _Shipped as `v0.4.0b1` → **`v0.4.0`** (January 2027)._
- **Surface upload health as a diagnostic entity** — an
  `uploads_failing` binary sensor, or the `httpsends` minus
  `httpsuccess` delta. That single number explains live-endpoint
  stalls, and users currently have to read raw JSON to find it. Would
  have turned [#7](https://github.com/jpettitt/purpleair-local/issues/7)
  into a self-diagnosis.
- **Drop the HACS `ignore: brands`** in
  [`.github/workflows/validate.yml`](.github/workflows/validate.yml)
  once the HACS validator recognises in-tree brand dirs. Brand assets
  ship under `custom_components/purpleair_local/brand/` per the Feb 2026
  Brands Proxy API change, but the validator still flags missing
  brands-repo entries.
- **Confirm live entities over a long run** — no unique_id churn, no
  runaway polling, live coordinator recovering cleanly after a dropped
  request. The testbed smoke test was short.
- Zeroconf discovery if PA firmware ever advertises one.
- Multi-sensor "site average" derived entity (outdoor average of all
  outdoor sensors). Needs to declare whether it consumes the averaged
  or live series.
- Smart channel fallback for primary on disagreement (lowest-short-
  term-variance — needs a small rolling history on the coordinator).
  Current v0.1 uses min(a, b) which is conservative for the canonical
  stuck-high failure mode.
- HA core upstream PR if there's demand.
