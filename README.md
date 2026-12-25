# Astronomical Dawn

`2027.ics` has one event a day at astronomical dawn, when the sun is 18° below the horizon.

`dawn.py` builds it. To rebuild it for a place: `python3 dawn.py build LAT LON`.
`python3 dawn.py sync` reads the location file the iPhone "Update Location" shortcut saves
to iCloud, and if the location has changed, rebuilds the calendar and pushes it here.
