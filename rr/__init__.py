from datetime import datetime, timedelta, timezone

utc_tz = datetime.now(timezone.utc)
nepali_tz = utc_tz + timedelta(hours=5, minutes=45)
__version__ = nepali_tz.strftime(r"%y.%m.%d.%H%M")
