"""Binary-sensor entities for PurpleAir Local.

Up to three entities per configured sensor:

  - **Online** — `connectivity` device class. Reflects whether the
    coordinator's most recent poll succeeded. Always created.
  - **Live online** — the same for the `?live=true` feed. Only created
    when live entities are enabled.
  - **Channel disagreement** — `problem` device class. Only created
    for dual-laser units; flips on when the A and B PM2.5 ATM
    readings drift apart by *both* the absolute and relative
    thresholds set in the options flow.

The disagreement rule uses PurpleAir's own data-quality criterion:
``|A − B| ≥ min_diff_ugm3 AND |A − B| / max(A, B) × 100 ≥ min_pct``.
Defaults are 5 µg/m³ and 70 %. Both thresholds must be crossed so the
sensor doesn't flap on small absolute differences at very low
concentrations (a vs. b of 0.1 vs. 0.4 µg/m³ is "75 % different" but
not actually meaningful).
"""

from __future__ import annotations

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    CONF_CHANNEL_DISAGREEMENT_MIN_DIFF_UGM3,
    CONF_CHANNEL_DISAGREEMENT_MIN_PCT,
    DEFAULT_CHANNEL_DISAGREEMENT_MIN_DIFF_UGM3,
    DEFAULT_CHANNEL_DISAGREEMENT_MIN_PCT,
    DOMAIN,
)
from .coordinator import PurpleAirCoordinator, PurpleAirRuntime
from .entity import PurpleAirEntity
from .models import channels_disagree


class _OnlineBinarySensor(PurpleAirEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.CONNECTIVITY
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(self, coordinator: PurpleAirCoordinator) -> None:
        super().__init__(coordinator)
        self._attr_unique_id = f"{self._sensor_id}_diag_online"
        self._attr_name = "Online"

    @property
    def available(self) -> bool:
        # Reporting connectivity is this entity's job, so a failed poll
        # must read `off`; inheriting the coordinator's availability
        # turned it `unavailable` instead, and `to: off` never fired.
        return True

    @property
    def is_on(self) -> bool:
        return self.coordinator.last_update_success


class _LiveOnlineBinarySensor(_OnlineBinarySensor):
    """Health of the `?live=true` feed, apart from the averaged one.

    Stays `on` while the coordinator rides out the sensor's block
    window on a cached reading: that window is normal, and `off` there
    would page the user every cycle. `Last live fetch` gives the strict
    view. Only exists while live entities are enabled, so a missing
    entity, not `off`, means live polling is switched off.
    """

    def __init__(self, coordinator: PurpleAirCoordinator) -> None:
        super().__init__(coordinator)
        # Not the `_live` id suffix the measurement twins use: this is
        # not a twin of `online`, which never rides out a failure.
        self._attr_unique_id = f"{self._sensor_id}_diag_live_online"
        self._attr_name = "Live online"


class _ChannelDisagreementBinarySensor(PurpleAirEntity, BinarySensorEntity):
    _attr_device_class = BinarySensorDeviceClass.PROBLEM

    def __init__(
        self,
        coordinator: PurpleAirCoordinator,
        *,
        min_diff_ugm3: float,
        min_pct: float,
    ) -> None:
        super().__init__(coordinator)
        self._min_diff_ugm3 = min_diff_ugm3
        self._min_pct = min_pct
        self._attr_unique_id = f"{self._sensor_id}_channel_disagreement"
        self._attr_name = "Channel disagreement"

    @property
    def is_on(self) -> bool | None:
        reading = self.coordinator.data
        if reading.channel_b is None:
            # Single-laser sensor — shouldn't have this entity at all,
            # but be defensive in case channel B disappears at runtime.
            return None

        a = reading.channel_a.pm2_5_atm
        b = reading.channel_b.pm2_5_atm
        if a is None or b is None:
            return None
        return channels_disagree(
            a, b, min_diff_ugm3=self._min_diff_ugm3, min_pct=self._min_pct
        )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    # Both binary sensors are averaged-only. `online` reflects the
    # canonical series (a live-endpoint hiccup shouldn't read as the
    # device being down), and channel disagreement is a slow-drift
    # judgement that raw single samples would only add noise to.
    runtime: PurpleAirRuntime = hass.data[DOMAIN][entry.entry_id]
    coordinator = runtime.averaged
    entities: list[BinarySensorEntity] = [_OnlineBinarySensor(coordinator)]
    if runtime.live is not None:
        entities.append(_LiveOnlineBinarySensor(runtime.live))

    if coordinator.data.is_dual_channel:
        options = entry.options
        entities.append(
            _ChannelDisagreementBinarySensor(
                coordinator,
                min_diff_ugm3=options.get(
                    CONF_CHANNEL_DISAGREEMENT_MIN_DIFF_UGM3,
                    DEFAULT_CHANNEL_DISAGREEMENT_MIN_DIFF_UGM3,
                ),
                min_pct=options.get(
                    CONF_CHANNEL_DISAGREEMENT_MIN_PCT,
                    DEFAULT_CHANNEL_DISAGREEMENT_MIN_PCT,
                ),
            )
        )

    async_add_entities(entities)
