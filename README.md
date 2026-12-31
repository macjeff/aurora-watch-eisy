# Aurora Watch

NEW: direct UD Mobile and Alexa alerts

Aurora Watch sends UD Mobile alerts straight to your phone and can say them on your Amazon Echo, with no program to write. Alexa alerts require the Alexa Devices plugin.

- Aurora Watch plugin: https://github.com/macjeff/aurora-watch-eisy
- Alexa Devices plugin: https://github.com/macjeff/alexa-devices-eisy

Aurora Watch tells you whether it is worth going out tonight to see the northern lights, and warns you when a solar wind surge is about to hit. It puts the aurora chance, the cloud cover forecast, the best hour to look and live solar wind readings into answers a program can use, from your own street address or ZIP code.

- Features included in Sky Watch: everything in Aurora Watch is already built into Sky Watch, so Sky Watch owners do not need this plugin.
- Want more than the northern lights? Sky Watch adds the Space Station and Tiangong passes, the planets, constellations, the Moon, bright stars, meteor showers, rocket launches and eclipses, with the same UD Mobile and Alexa alerts: $5 after a 7-day free trial. https://github.com/macjeff/sky-watch-eisy
- Worth Going Out Tonight: Yes, Maybe, No Too Cloudy or No Aurora Expected, with the best hour to look.
- Aurora surge warning from the NOAA solar wind satellite: Quiet, Building or Surge Likely, with the minutes until it reaches Earth.
- Aurora now and the next three nights, with the Kp number, solar storm level, chance overhead and cloud cover.
- Space Weather node: solar flares, radio blackout, radiation storm and geomagnetic storm levels.
- Make a program to alert you or turn off the outdoor lights.
- NOAA and National Weather Service data, no account or key.
- Northern hemisphere; address lookup and cloud cover United States only.
- The outlook is an estimate.
- Optional daily report: set report_time and get one message a day with tonight, the best time and the next two nights.
- Extra alerts: worth going out tonight, aurora now, solar wind surge, big solar flare (X class, or M5 and up with flare_alert = m), a solar storm heads-up (set storm_level) and aurora data stopped.

### UD Mobile alerts, step by step
1. On your phone, install the UD Mobile app, sign in to your eisy and allow notifications.
2. Open the Aurora Watch Configuration page, add the setting phone_alerts with the value yes, and press Save.
3. Optional: to alert one UD Mobile group only, add alert_group with the group name exactly as UD Mobile shows it.
4. Reload the eisy page, open the Aurora Watch controller node and press Send Test Alert. Your phone gets a test alert.

### Alexa alerts, step by step (requires the Alexa Devices plugin)
1. In the eisy plugin store, install Alexa Devices (version 2.2 or newer): https://github.com/macjeff/alexa-devices-eisy
2. In your Amazon account, turn on 2-step verification with an authenticator app (text message codes do not work).
3. On the Alexa Devices Configuration page enter your Amazon email and password.
4. Type a new 6 digit code from the authenticator app in code within about 30 seconds, press Save and restart Alexa Devices once.
5. Wait about 2 minutes until your Echo devices show as nodes. Do not restart again while it says Signing in.
6. On the Aurora Watch Configuration page add the setting alexa_alerts with the value yes and press Save. No restart is needed.
7. Reload the eisy page, open the Aurora Watch controller node and press Send Test Alert. Your Echo says: Aurora Watch. Test alert. Spoken alerts are working.
Optional: alexa_device picks one Echo or speaker group by its name (for example Kitchen) or its number from the Alexa Devices Set Target list; empty means every Echo. alexa_message sets your own wording.

## Plugin setup

1. In the eisy plugin store, install Aurora Watch.
2. On its Configuration page type your US street address in address, or your 5 digit ZIP code in zip_code, and press Save Changes. Wait about a minute.
3. Open the Aurora Now node: Worth Going Out Tonight, the best time and the surge warning are there.

Free.

## Version 1.0.1 (December 31)
Added "Incl. in Sky Watch" to the plugin description and help, so Sky Watch owners can see right away that they already have the northern lights. No change to how the plugin works.
