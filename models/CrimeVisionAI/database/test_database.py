from datetime import datetime
from event_logger import log_event

log_event(
    datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    1,
    "Fighting",
    87.5,
    "alerts/test.jpg"
)

print("Database Updated Successfully!")