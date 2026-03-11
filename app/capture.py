import mss
import mss.tools
from datetime import datetime
import os


def capture_region(x, y, w, h):

    filename = f"region_{datetime.now().strftime('%H%M%S')}.png"
    path = os.path.join(os.getcwd(), filename)

    try:
        with mss.mss() as sct:
            monitor = {
                "top": y,
                "left": x,
                "width": w,
                "height": h
            }

            screenshot = sct.grab(monitor)

            mss.tools.to_png(
                screenshot.rgb,
                screenshot.size,
                output=path
            )

        print("[INFO] Screenshot saved:", path)

        return path

    except Exception as e:
        print("[ERROR] Screenshot capture failed:", e)
        raise