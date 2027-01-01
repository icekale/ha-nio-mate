"""Names used in more than one place."""

from datetime import timedelta
from typing import Final

DOMAIN: Final = "nio_mate"

# An entry without a server only brings the card, for cars that arrive over MQTT.
CONF_CARD_ONLY: Final = "card_only"

# NIO Mate answers from its own records and reads the cars at its own intervals, so asking often
# means no more requests to NIO. It only shows a new reading sooner.
UPDATE_INTERVAL: Final = timedelta(seconds=30)

DEFAULT_PORT: Final = 17861
