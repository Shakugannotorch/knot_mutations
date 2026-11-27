import sys
import doctest

from . import certificate, query

modules = [certificate, query]


def run_tests(verbose=False):
    """
    Run the doctests in every module listed in ``modules``.
    Returns the total number of failures (0 means success).
    """
    failed = 0
    for module in modules:
        result = doctest.testmod(
            module,
            verbose=verbose,
            optionflags=doctest.NORMALIZE_WHITESPACE | doctest.ELLIPSIS,
        )
        print(f"{module.__name__}: {result}")
        failed += result.failed
    return failed


if __name__ == "__main__":
    sys.exit(run_tests(verbose="-v" in sys.argv))
