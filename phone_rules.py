"""Which node values send a phone alert."""
TITLE = 'Aurora Watch'
# (nodedef, driver, label, bad values or 'count', words, good values)
RULES = [('night', 'ST', 'aurora tonight:', {2}, {2: 'Likely'}, {0, 1})]
QUIET = ('aurora tonight:',)
