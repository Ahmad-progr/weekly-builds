# Week 3: Daily AQI Tracker in Python

Every winter we hear that the air is bad. What I wanted to know was how bad, in which city, and in which month. This program answers that from 14,414 daily readings across 39 cities and towns in Pakistan, January 2025 to 20 December 2026.

It started as my first-semester lab project for Applications of ICT, so it sticks to what the course covered: functions, lists, loops and files. There are no libraries to install.

## How to run it

You need Python 3.

```bash
cd week-03-aqi-tracker
python daily_aqi_tracker.py
```

Run it from this folder, because it looks for `pakistan_air_quality.csv` next to it.

## What it does

1. **City summary:** average, worst day, cleanest day, and how many days fell in each category
2. **Month by month:** which months are worst in a city
3. **Find a date:** the AQI on one day, with advice on going outside
4. **Ten worst days** in a city
5. **Add a new reading** of your own, kept in a separate file
6. **Save a city report** as a text file

You can type part of a city's name, so `raw` finds Rawalpindi.

```
============================================================
                 AIR QUALITY REPORT: LAHORE
============================================================
  Days recorded      : 716
  Average PM2.5      : 102.7
  AQI at the average : 184 (Unhealthy)
  Worst day          : 03 Jan 2025 (AQI 725)
  Cleanest day       : 01 Sep 2025 (AQI 61)
  Unhealthy or worse : 63% of days
------------------------------------------------------------
  CATEGORY         DAYS   SHARE
------------------------------------------------------------
  Good                0      0%
  Moderate           64      9%   ####
  Sensitive         203     28%   ##############
  Unhealthy         234     33%   ################
  Very Unhealthy    147     21%   ##########
  Hazardous          68      9%   ####
============================================================
```

Lahore did not have one "Good" day in the data.

## How it works

- The readings sit in three lists, `dates`, `cities` and `values`. The same position in each list belongs to the same reading.
- `get_aqi` turns PM2.5 (tiny smog particles, in micrograms per cubic metre) into an AQI number, using the US EPA's 2024 breakpoints. It finds the right band, then works out how far into the band the reading is.
- `make_summary` builds the report as a list of lines. The screen and the saved file both use it, so they always match.
- Every question checks its answer and asks again if it can't use it.

## Good to know

- Lahore and Karachi go back to early 2025, but many smaller towns only start in November 2025 or April 2026. Compare cities in the same month, not across the whole period.
- The official AQI stops at 500. On the very worst days this program keeps counting, which is how Lahore reaches 725.

## Where the data comes from

The readings are from air quality monitors published by [OpenAQ](https://openaq.org), mostly run by AirGradient and Hawanama (Pakistan Air Quality Initiative) and shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I used the copy collected by [lahore-air-quality-watch](https://github.com/Haider7800/lahore-air-quality-watch), where every station and its licence is listed.

What was changed: hourly readings became daily averages, days with under 18 hours of readings and faulty stations were left out, and a city with several stations uses the middle value.
