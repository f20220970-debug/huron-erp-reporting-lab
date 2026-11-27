import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(__file__))); import run
def test_all_errors_rejected():
    o=run.main(); assert o['rejected']==o['injected_errors']
