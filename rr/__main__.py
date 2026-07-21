import sys
from types import TracebackType


# This hook is required because it handles all exceptions from all threads
# including pyqt and prevents the script from closing
# and allowing script to update
def excepthook(exc_type: type, value: BaseException, tb: TracebackType):
    import traceback
    from tkinter.messagebox import showerror  # type: ignore

    tb_format = "".join(traceback.format_exception(exc_type, value, tb))
    print(tb_format, end="")
    showerror("Unhandled Exception", tb_format)


def main(prod: bool = True):
    sys.excepthook = excepthook

    # imports are intentionally kept inside the function
    # so that updater can start before imports which
    # can raise exceptions
    from rr.gui.app import main as app_main

    app_main(prod=prod)


if __name__ == "__main__":
    main()
