# ==========================================
# Standard Library
# ==========================================
from utils.config import load_config
import cv2

# ==========================================
# Project Modules
# ==========================================
from services.camera import connect_camera
from services.detection import load_model, detect
from services.email_service import send_email_async
from utils.logger import logger

# ==========================================
# Configurations
# ==========================================
config = load_config()

camera = config["camera"]

model_path = config["model"]["path"]
confidence = config["model"]["confidence"]

split_line = config["detection"]["split_line"]
check_interval = config["detection"]["check_interval_seconds"]
alert_after = config["detection"]["alert_after_seconds"]

sender_email = config["email"]["sender"]
sender_password = config["email"]["app_password"]
receiver_email = config["email"]["receiver"]
# ==========================================
# Load YOLO Model
# ==========================================
model = load_model(model_path)
logger.info("✅ YOLO Model Loaded Successfully.")

# ==========================================
# Connect Camera / Video
# ==========================================
cap = connect_camera(config)
logger.info("✅ Camera Connected Successfully.")

# ==========================================
# Camera FPS
# ==========================================
fps = cap.get(cv2.CAP_PROP_FPS)

if fps <= 0:
    fps = 25

frames_to_skip = int(fps * check_interval)

if frames_to_skip <= 0:
    frames_to_skip = 1

ALERT_THRESHOLD = int(alert_after / check_interval)

print("----------------------------------")
print(f"FPS                : {fps}")
print(f"Check Interval     : {check_interval} sec")
print(f"Frames To Skip     : {frames_to_skip}")
print(f"Alert After        : {ALERT_THRESHOLD} checks")
print("----------------------------------")

# ==========================================
# Variables
# ==========================================
frame_count = 0

dirty_checks_r1 = 0
dirty_checks_r2 = 0

# ==========================================
# Main Loop
# ==========================================
while True:

    ret, frame = cap.read()

    if not ret:
        print("End of Stream.")
        break

    frame_count += 1

    # Skip frames until next check
    if frame_count % frames_to_skip != 0:

        cv2.imshow("Restaurant Table Monitor", frame)

        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

        continue

    # Run Detection
    frame, left_dirty, right_dirty = detect(
        model,
        frame,
        confidence,
        split_line,
    )

    # -----------------------------
    # Region 1
    # -----------------------------
    if left_dirty:

        dirty_checks_r1 += 1

        if dirty_checks_r1 >= ALERT_THRESHOLD:

            logger.warning("Left Table Dirty")

            send_email_async(
                sender_email,
                sender_password,
                receiver_email,
                "Left Table Dirty",
                "Left table has remained dirty for the configured duration."
            )

            dirty_checks_r1 = 0

    else:
        dirty_checks_r1 = 0

    # -----------------------------
    # Region 2
    # -----------------------------
    if right_dirty:

        dirty_checks_r2 += 1

        if dirty_checks_r2 >= ALERT_THRESHOLD:

            logger.warning("Right Table Dirty")

            send_email_async(
                sender_email,
                sender_password,
                receiver_email,
                "Right Table Dirty",
                "Right table has remained dirty for the configured duration."
            )

            dirty_checks_r2 = 0

    else:
        dirty_checks_r2 = 0

    # Draw Split Line
    h, w, _ = frame.shape

    cv2.line(
        frame,
        (split_line, 0),
        (split_line, h),
        (0, 0, 255),
        2,
    )

    cv2.imshow("Restaurant Table Monitor", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

# ==========================================
# Cleanup
# ==========================================
cap.release()
cv2.destroyAllWindows()
logger.info("Monitoring Stopped.")