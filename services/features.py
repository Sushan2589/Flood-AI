"""Reference-compatible feature approximations, not reconstructed training data."""
from datetime import timedelta
from math import cos, pi, sin


def features(rows):
    if len(rows) < 7 or any(b.day-a.day != timedelta(days=1) for a, b in zip(rows, rows[1:])):
        raise ValueError("Seven consecutive days required")
    last = rows[-1]
    q, prev = last.main, rows[-2].main
    delta = q-prev
    upstream = last.glacier + last.upper
    mean = (q+prev)/2
    out = dict(q_main=q, q_glacier=last.glacier, q_upper=last.upper, q_lower=last.lower,
               q_diff1=delta, q_diff2=1.5*delta, q_diff3=2*delta, q_accel=delta/4,
               q_pct_change1=max(-2, min(5, delta/max(.1, prev))))
    # The serving app uses scaled two-day proxies for these named windows.
    for window, factor, spread in [(3, 1, .5), (7, .92, .6), (14, .88, .7), (30, .82, .8)]:
        out[f"q_mean_{window}d"] = mean*factor
        out[f"q_max_{window}d"] = max(q, prev)
        out[f"q_std_{window}d"] = abs(delta)*spread
    out.update(q_ratio_to_14d=q/(out["q_mean_14d"]+.1),
               q_glacier_diff1=last.glacier*.15 if delta > 0 else 0,
               q_upper_diff1=last.upper*.15 if delta > 0 else 0,
               q_upstream_sum=upstream, q_upstream_ratio=upstream/(q+.1),
               q_basin_gradient=last.lower-last.upper)

    rain3, rain7 = (sum(r.rain for r in rows[-n:]) for n in (3, 7))
    upper_rain = last.rain*.75
    basin = (last.rain+upper_rain)/2
    soil = min(50, max(10, round(last.moisture*100)))/100
    melt = max(0, last.high-6)*(last.solar/10)
    out.update(basin_precip=basin, basin_rain=basin,
               rain_intensity_mid=last.rain/(last.hours+.5),
               rain_intensity_upper=upper_rain/(last.hours+.5),
               basin_rain_3d=rain3, basin_rain_7d=rain7,
               basin_rain_14d=rain7*1.6, basin_rain_30d=rain7*2.8,
               antecedent_precip_idx=rain3*.65,
               soil_top=soil, soil_mid=soil, soil_deep=soil,
               soil_top_diff3=.04 if rain3 > 40 else -.01, runoff_potential=basin*soil**2,
               glacier_tmax=last.high-6, glacier_tmin=last.low-6,
               valley_tmax=last.high, valley_tmin=last.low, glacier_solar=last.solar,
               glacier_snow=last.snow, glacier_snow_7d=last.snow*2,
               glacier_snow_14d=last.snow*3.5, glacial_melt_energy=melt,
               glacial_melt_3d=melt*3, glacial_melt_7d=melt*6.5,
               rain_on_snow=upper_rain if last.snow*3.5 > .5 else 0,
               water_balance_7d=rain7-max(1, last.high*.18)*7)
    for n in (1, 2):
        angle = 2*n*pi*(last.day.month*30-15)/365.25
        out[f"sin_doy{n}"] = sin(angle)
        out[f"cos_doy{n}"] = cos(angle)
    return out
