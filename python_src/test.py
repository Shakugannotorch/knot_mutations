import sys
import doctest
this_module = sys.modules[__name__]

def run_tests():
    result = doctest.testmod(this_module)
    print('knot_mutations: ' + repr(result))

if __name__ == '__main__':
    run_tests()
