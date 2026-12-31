"""Aurora Watch: NOAA Space Weather Prediction Center Kp forecast, aurora map, solar wind, flares and
storm scales, with cloud cover from the National Weather Service. The numbers come from aurora_core.py."""
import udi_interface

import aurora_core as core
import kit

LOGGER = udi_interface.LOGGER
NIGHTS = ('Aurora Tonight', 'Aurora Tomorrow Night', 'Aurora In 2 Nights')


class Now(udi_interface.Node):
    id = 'now'
    drivers = [
        {'driver': 'ST', 'value': 0, 'uom': 25, 'name': 'Aurora'},
        {'driver': 'GV1', 'value': 0, 'uom': 51, 'name': 'Chance Overhead'},
        {'driver': 'GV2', 'value': 0, 'uom': 56, 'name': 'Kp Now'},
        {'driver': 'GV3', 'value': 0, 'uom': 25, 'name': 'Solar Storm'},
        {'driver': 'GV4', 'value': 0, 'uom': 56, 'name': 'Kp Needed Here'},
        {'driver': 'GV5', 'value': 0, 'uom': 25, 'name': 'Worth Going Out Tonight'},
        {'driver': 'GV6', 'value': 0, 'uom': 25, 'name': 'Best Night This Week'},
        {'driver': 'GV7', 'value': 0, 'uom': 56, 'name': 'Hours of Darkness Tonight'},
        {'driver': 'GV8', 'value': 0, 'uom': 51, 'name': 'Moon Lit Tonight'},
        {'driver': 'GV9', 'value': 1440, 'uom': 25, 'name': 'Best Time Tonight'},
        {'driver': 'GV10', 'value': 0, 'uom': 56, 'name': 'Solar Wind Speed km per s'},
        {'driver': 'GV11', 'value': 0, 'uom': 56, 'name': 'Bz nT'},
        {'driver': 'GV12', 'value': 3, 'uom': 25, 'name': 'Aurora Surge'},
        {'driver': 'GV13', 'value': 0, 'uom': 45, 'name': 'Surge Minutes Away'},
    ]
    commands = {}


class Night(udi_interface.Node):
    id = 'night'
    drivers = [
        {'driver': 'ST', 'value': 0, 'uom': 25, 'name': 'Aurora'},
        {'driver': 'GV1', 'value': 0, 'uom': 56, 'name': 'Highest Kp'},
        {'driver': 'GV2', 'value': 0, 'uom': 25, 'name': 'Solar Storm'},
        {'driver': 'GV3', 'value': 0, 'uom': 51, 'name': 'Cloud Cover'},
    ]
    commands = {}


class Space(udi_interface.Node):
    id = 'space'
    drivers = [
        {'driver': 'ST', 'value': 0, 'uom': 25, 'name': 'Radio Blackout Now'},
        {'driver': 'GV1', 'value': 0, 'uom': 25, 'name': 'Radiation Storm Now'},
        {'driver': 'GV2', 'value': 0, 'uom': 25, 'name': 'Flare Class Now'},
        {'driver': 'GV3', 'value': 0, 'uom': 56, 'name': 'Flare Strength Now'},
        {'driver': 'GV4', 'value': 0, 'uom': 25, 'name': 'Biggest Flare 6 Hours'},
        {'driver': 'GV5', 'value': 0, 'uom': 56, 'name': 'Biggest Flare Strength'},
        {'driver': 'GV6', 'value': 0, 'uom': 25, 'name': 'Geomagnetic Storm Now'},
        {'driver': 'GV7', 'value': 0, 'uom': 25, 'name': 'Storm Forecast Tomorrow'},
        {'driver': 'GV8', 'value': 0, 'uom': 25, 'name': 'Storm Forecast In 2 Days'},
    ]
    commands = {}


def setup(ctl):
    kit.start_nodes(ctl, [(Now, 'now', 'Aurora Now')] +
                    [(Night, 'night%d' % n, name) for n, name in enumerate(NIGHTS)] +
                    [(Space, 'space', 'Space Weather')])


def refresh_now(ctl):
    def work(params):
        here, _state = kit.location(ctl, params)
        s = core.snapshot(here)
        node = ctl._nodes['now']
        node.setDriver('ST', s['out'])
        if s['chance'] is not None:
            node.setDriver('GV1', s['chance'])
        node.setDriver('GV2', round(s['kp'], 2))
        node.setDriver('GV3', s['storm'])
        node.setDriver('GV4', s['needed'])
        node.setDriver('GV5', s['worth'])
        node.setDriver('GV6', s['best_night'])
        node.setDriver('GV7', s['dark_hours'])
        node.setDriver('GV8', s['moon'])
        node.setDriver('GV9', 1440 if s['best_time'] is None else s['best_time'])
        node.setDriver('GV10', s['speed'])
        node.setDriver('GV11', s['bz'])
        node.setDriver('GV12', s['surge'])
        node.setDriver('GV13', s['minutes'] if s['surge'] in (1, 2) else 0)
        for n, found in enumerate(s['nights']):
            night = ctl._nodes['night%d' % n]
            night.setDriver('ST', found['out'])
            night.setDriver('GV1', round(found['kp'], 2))
            night.setDriver('GV2', found['storm'])
            if found['clouds'] is not None:
                night.setDriver('GV3', found['clouds'])
        sp, space = s['space'], ctl._nodes['space']
        for driver, key in (('ST', 'r'), ('GV1', 's'), ('GV2', 'flare'), ('GV3', 'flare_n'), ('GV4', 'big'),
                            ('GV5', 'big_n'), ('GV6', 'g_now'), ('GV7', 'g1'), ('GV8', 'g2')):
            space.setDriver(driver, sp[key])
        ctl._au_last = {'nights': s['nights'], 'worth': s['worth'], 'now': s['out'], 'kp': s['kp'],
                        'chance': s['chance'] or 0, 'needed': s['needed'], 'best_time': s['best_time'],
                        'surge': s['surge'], 'bz': s['bz'], 'speed': s['speed'], 'minutes': s['minutes'],
                        'space': sp}
        try:
            import au_alerts
            au_alerts.after(ctl)
        except Exception as ex:
            LOGGER.warning('Aurora Watch: extra alerts failed: %s', ex)
    kit.run(ctl, 'Aurora Watch', work)
