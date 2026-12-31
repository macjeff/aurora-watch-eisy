"""Daily report: one UD Mobile and/or spoken message at a time of day.
Off until the setting report_time is filled in (for example 7:00 AM or 07:00). report_group sends it
to another UD Mobile group than alert_group."""
import json
import logging
import os
import re
import threading
import time

LOGGER = logging.getLogger('udi_interface')
WARMUP = 240
LATE = 90
DIRS = ('', 'North', 'Northeast', 'East', 'Southeast', 'South', 'Southwest', 'West', 'Northwest')


def parse_time(value):
    m = re.match(r'^\s*(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\s*$', str(value or '').lower())
    if not m:
        return None
    hour, minute, half = int(m.group(1)), int(m.group(2) or 0), m.group(3)
    if half == 'pm' and hour < 12:
        hour += 12
    if half == 'am' and hour == 12:
        hour = 0
    if hour > 23 or minute > 59:
        return None
    return hour, minute


def body(ctl):
    info = getattr(ctl, '_au_last', None)
    if not info or not info.get('nights'):
        return ''
    words = ('not likely', 'possible low in the north', 'likely')
    parts = []
    for name, n in zip(('Tonight', 'Tomorrow night', 'In 2 nights'), info['nights']):
        sky = '' if n['clouds'] is None else ', clouds %d%%' % n['clouds']
        parts.append('%s %s (Kp %.1f%s)' % (name, words[min(n['out'], 2)], n['kp'], sky))
    worth = ('no aurora expected', 'too cloudy', 'maybe', 'yes')[min(info.get('worth', 0), 3)]
    best = info.get('best_time')
    when = ''
    if best is not None and info.get('worth', 0) >= 2:
        when = ' Best time about %d %s.' % ((best // 60) % 12 or 12, 'PM' if best >= 720 else 'AM')
    return 'Aurora Watch. Worth going out tonight: %s.%s %s.' % (worth, when, '; '.join(parts))


def _mine(ctl):
    import au_alerts
    return au_alerts.settings(ctl)


def send_now(ctl, p):
    import phone_alerts
    import say_alerts
    words = body(ctl)
    if not words:
        return False
    sent = False
    if phone_alerts.enabled(p):
        group = str(p.get('report_group', '')).strip() or str(p.get('alert_group', '')).strip()
        sent = phone_alerts.send(ctl, 'Aurora Watch', words, dict(p, alert_group=group)) or sent
    if say_alerts.enabled(p):
        sent = say_alerts.say(ctl, p, 'Aurora Watch', words) or sent
    return sent


def _run(ctl):
    path = os.path.join(ctl.persist_dir, 'report_state.json')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            state = json.load(f)
    except Exception:
        state = {}
    time.sleep(WARMUP)
    while True:
        try:
            p = _mine(ctl)
            at = parse_time(p.get('report_time'))
            now = time.localtime()
            today = time.strftime('%Y-%m-%d', now)
            if at and state.get('day') != today:
                late = (now.tm_hour * 60 + now.tm_min) - (at[0] * 60 + at[1])
                if 0 <= late <= LATE and send_now(ctl, p):
                    state['day'] = today
                    with open(path, 'w', encoding='utf-8') as f:
                        json.dump(state, f)
        except Exception as ex:
            LOGGER.warning('Daily report failed: %s', ex)
        time.sleep(60)


def watch(ctl):
    if not getattr(ctl, '_report_thread', None):
        ctl._report_thread = threading.Thread(target=_run, args=(ctl,), daemon=True)
        ctl._report_thread.start()


def test(ctl):
    p = _mine(ctl)
    if parse_time(p.get('report_time')) and send_now(ctl, p):
        LOGGER.warning('Test report sent')
