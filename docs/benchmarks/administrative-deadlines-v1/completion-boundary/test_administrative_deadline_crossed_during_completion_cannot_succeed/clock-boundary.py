import runpy, time
original = time.time
calls = 0
def clock():
    global calls
    calls += 1
    return original() + (0 if calls == 1 else 1)
time.time = clock
runpy.run_path('/Users/eugenetalygin/repo-self/skm-solver/scripts/investigation_control.py', run_name='__main__')
