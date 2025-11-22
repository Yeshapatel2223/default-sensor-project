import sys
import traceback

def error_message_detail(error, error_detail: sys):
    _, _, exc_tb = traceback.sys.exc_info()

    if exc_tb is None:
        # Case: Custom raised errors (no traceback available)
        file_name = "N/A"
        line_number = "N/A"
    else:
        file_name = exc_tb.tb_frame.f_code.co_filename
        line_number = exc_tb.tb_lineno

    error_message = f"Error in file [{file_name}] at line [{line_number}] → {str(error)}"
    return error_message


class CustomException(Exception):
    def __init__(self, error_message, error_detail: sys):
        super().__init__(error_message)
        self.error_message = error_message_detail(error_message, error_detail)

    def __str__(self):
        return self.error_message
