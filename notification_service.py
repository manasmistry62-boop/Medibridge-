import json
import os

from datetime import datetime

from pywebpush import webpush, WebPushException

from database import SessionLocal
from models import DeviceToken

from dotenv import load_dotenv

load_dotenv()


VAPID_PRIVATE_KEY = os.getenv("VAPID_PRIVATE_KEY")
VAPID_PUBLIC_KEY = os.getenv("VAPID_PUBLIC_KEY")
VAPID_CLAIMS_EMAIL = os.getenv(
    "VAPID_CLAIMS_EMAIL",
    "mailto:medibridge@example.com"
)


def send_notification(
    user_id,
    title,
    message
):
    """
    Send Web Push notification to all active
    devices belonging to a user.
    """

    db = SessionLocal()

    try:

        tokens = (
            db.query(DeviceToken)
            .filter(
                DeviceToken.user_id == user_id,
                DeviceToken.is_active == True
            )
            .all()
        )

        if not tokens:

            print(
                f"No active device token for user {user_id}"
            )

            return False


        payload = json.dumps({
            "title": title,
            "body": message
        })


        success = False


        for device in tokens:

            try:

                subscription = json.loads(
                    device.token
                )


                webpush(

                    subscription_info=subscription,

                    data=payload,

                    vapid_private_key=
                        VAPID_PRIVATE_KEY,

                    vapid_claims={
                        "sub":
                            VAPID_CLAIMS_EMAIL
                    }
                )


                success = True

                print(
                    f"🔔 Push notification sent "
                    f"to {user_id}"
                )


            except WebPushException as e:

                print(
                    f"Push failed: {e}"
                )

                # Expired / invalid token
                if "410" in str(e) or "404" in str(e):

                    device.is_active = False


            except Exception as e:

                print(
                    f"Notification error: {e}"
                )


        db.commit()

        return success


    finally:

        db.close()