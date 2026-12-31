"""Extra Aurora Watch alerts. alert_skip names: worth going out, aurora now, solar storm, surge, flare, aurora data.
aurora_group sends them to another UD Mobile group than alert_group. storm_level (1 to 5) turns on solar storm."""
import datetime
import json
import logging
import os
import threading
import time

LOGGER = logging.getLogger('udi_interface')
STALE_HOURS = 24
STORM = ('', 'minor G1', 'moderate G2', 'strong G3', 'severe G4', 'extreme G5')
FLARE = ('A', 'B', 'C', 'M', 'X')
SURGE_GAP = 3 * 3600


def skipped(p, name):
    return name in [x.strip().lower() for x in str(p.get('alert_skip', '')).split(',') if x.strip()]


def settings(ctl):
    import phone_alerts
    return phone_alerts.local(ctl, dict(getattr(ctl, '_params', {}) or {}))


def _tell(ctl, p, title, words):
    import phone_alerts
    import say_alerts
    spoken = say_alerts.say(ctl, p, 'Aurora Watch', '%s. %s' % (title, words))
    group = str(p.get('aurora_group', '')).strip() or str(p.get('alert_group', '')).strip()
    sent = phone_alerts.send(ctl, title, words, dict(p, alert_group=group)) if phone_alerts.enabled(p) else False
    return bool(sent or spoken)


def _load(ctl):
    path = os.path.join(ctl.persist_dir, 'au_alert_state.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return path, json.load(f)
    except Exception:
        return path, {}


def _save(path, state):
    try:
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(state, f)
    except OSError as ex:
        LOGGER.warning('Aurora Watch: could not save alert state: %s', ex)


def _level(p):
    try:
        v = int(float(str(p.get('storm_level', '')).strip()))
        return v if 1 <= v <= 5 else None
    except ValueError:
        return None


def after(ctl, now=None):
    """Called after every good check; ctl._au_last holds the numbers."""
    p = settings(ctl)
    now = now or time.time()
    info = getattr(ctl, '_au_last', None) or {}
    path, state = _load(ctl)
    before = json.dumps(state, sort_keys=True)
    local = datetime.datetime.fromtimestamp(now)
    dark = local.hour >= 16 or local.hour < 6
    night = (local.date() - datetime.timedelta(days=1 if local.hour < 6 else 0)).isoformat()
    state['ok_at'] = now
    if state.get('stale'):
        state['stale'] = False
        if not skipped(p, 'aurora data'):
            _tell(ctl, p, 'Aurora data is back', 'Space weather data is coming in again.')
    tonight = (info.get('nights') or [None])[0]
    if tonight and dark:
        clouds = tonight['clouds']
        sky = '' if clouds is None else ' Clouds %d%%.' % clouds
        if info.get('worth') == 3 and state.get('worth') != night and not skipped(p, 'worth going out'):
            if _tell(ctl, p, 'Worth going out tonight', 'Aurora is likely tonight, highest Kp %.1f.%s' % (tonight['kp'], sky)):
                state['worth'] = night
        if info.get('now') == 2 and state.get('now') != night and not skipped(p, 'aurora now'):
            if _tell(ctl, p, 'Aurora happening now', 'Aurora may be visible right now, Kp %.1f, chance overhead %s%%.%s' % (
                    info.get('kp', 0), info.get('chance', 0), sky)):
                state['now'] = night
    want = _level(p)
    if want:
        top = max([n['storm'] for n in info.get('nights') or []], default=0)
        key = '%s:%d' % (local.date().isoformat(), top)
        if top >= want and state.get('storm') != key and not skipped(p, 'solar storm'):
            if _tell(ctl, p, 'Solar storm coming', 'A %s geomagnetic storm is forecast in the next three nights.' % STORM[min(top, 5)]):
                state['storm'] = key
    _surge(ctl, p, info, tonight, dark, state, now)
    _flare(ctl, p, info, state, now)
    if json.dumps(state, sort_keys=True) != before:
        _save(path, state)


def _surge(ctl, p, info, tonight, dark, state, now):
    """Solar wind pointing south and strong: the aurora often brightens within the hour."""
    if info.get('surge') != 2 or not dark or skipped(p, 'surge') or now - state.get('surge_at', 0) < SURGE_GAP:
        return
    # only worth a message if a surge could reach this far south and the sky is not solid cloud
    top = max(info.get('kp', 0), (tonight or {}).get('kp', 0)) + 2.0
    clouds = (tonight or {}).get('clouds')
    if info.get('needed', 9) > top or (clouds is not None and clouds > 80):
        return
    sky = '' if clouds is None else ' Clouds %d%%.' % clouds
    words = 'Solar wind is strong and pointing south (%s nT, %s km per second). The aurora may brighten in about %d minutes.%s' % (
        info.get('bz'), info.get('speed'), info.get('minutes', 0), sky)
    if _tell(ctl, p, 'Aurora surge coming', words):
        state['surge_at'] = now


def _flare(ctl, p, info, state, now):
    """A big solar flare: X class, or M5 and bigger when flare_alert is m."""
    space = info.get('space') or {}
    if skipped(p, 'flare') or not space.get('big_time') or now - space['big_time'] > 3 * 3600:
        return
    low = 5e-5 if str(p.get('flare_alert', 'x')).strip().lower() == 'm' else 1e-4
    if space.get('big_flux', 0) < low or state.get('flare') == space['big_time']:
        return
    words = '%s %s%.1f solar flare was seen. Radio blackout level R%d. It can cause shortwave radio and GPS problems on the sunlit side of Earth.' % (
        'An' if FLARE[space.get('big', 0)] in 'AMX' else 'A', FLARE[space.get('big', 0)], space.get('big_n', 0), space.get('r', 0))
    if _tell(ctl, p, 'Big solar flare', words):
        state['flare'] = space['big_time']


def _stale_check(ctl):
    p = settings(ctl)
    path, state = _load(ctl)
    if not state.get('ok_at'):
        state['ok_at'] = time.time()
        _save(path, state)
        return
    hours = (time.time() - state['ok_at']) / 3600.0
    if hours >= STALE_HOURS and not state.get('stale') and not skipped(p, 'aurora data'):
        if _tell(ctl, p, 'Aurora data stopped', 'No new space weather data for %d hours.' % hours):
            state['stale'] = True
            _save(path, state)


def _run(ctl):
    time.sleep(300)
    while True:
        try:
            _stale_check(ctl)
        except Exception as ex:
            LOGGER.warning('Aurora Watch data check failed: %s', ex)
        time.sleep(600)


def watch(ctl):
    if not getattr(ctl, '_au_alert_thread', None):
        ctl._au_alert_thread = threading.Thread(target=_run, args=(ctl,), daemon=True)
        ctl._au_alert_thread.start()
