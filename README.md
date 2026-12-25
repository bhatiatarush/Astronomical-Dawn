# Astronomical Dawn

`2027.ics` has one event a day at astronomical dawn, when the sun is 18° below the horizon.

Subscribe: `webcal://bhatiatarush.github.io/Astronomical-Dawn/2027.ics`

An iPhone shortcut sends a rounded location to the "Update dawn times" workflow, which runs
`dawn.py` and republishes the calendar if the times changed. To build it by hand:
`python3 dawn.py build LAT LON`.
