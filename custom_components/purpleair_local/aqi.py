"""PurpleAir mass-to-AQI conversions and published correction formulas.

Delegates all 2024-revised US EPA PM2.5 AQI calculations, correction formulas
(EPA Barkjohn 2021, EPA extended Weissert 2025, AQandU, LRAPA), None-tolerant
wrappers, and multi-region color schemes (US EPA, EU EAQI, UK DAQI) to
``purpleair_api.PurpleAirAQI``.

This module re-exports the integration's public symbols so callers and tests
keep their existing import paths without duplicating the math locally.
"""

from __future__ import annotations

from purpleair_api.PurpleAirAQI import (
    AQI_COLOR_SCHEME_EU_EAQI,
    AQI_COLOR_SCHEME_UK_DAQI,
    AQI_COLOR_SCHEME_US_EPA,
    AQI_COLOR_SCHEMES_ALL,
    AqiCategory,
    aqi_aqandu,
    aqi_band,
    aqi_category,
    aqi_epa,
    aqi_epa_extended,
    aqi_lrapa,
    aqi_raw,
    correct_aqandu,
    correct_epa,
    correct_epa_extended,
    correct_lrapa,
    pm25_to_aqi,
)

__all__ = [
    "AQI_COLOR_SCHEME_EU_EAQI",
    "AQI_COLOR_SCHEME_UK_DAQI",
    "AQI_COLOR_SCHEME_US_EPA",
    "AQI_COLOR_SCHEMES_ALL",
    "AqiCategory",
    "aqi_aqandu",
    "aqi_band",
    "aqi_category",
    "aqi_epa",
    "aqi_epa_extended",
    "aqi_lrapa",
    "aqi_raw",
    "correct_aqandu",
    "correct_epa",
    "correct_epa_extended",
    "correct_lrapa",
    "pm25_to_aqi",
]
