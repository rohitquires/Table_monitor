import cv2


def connect_camera(config):

    if config["camera"]["mode"] == "video":

        source = config["camera"]["video_path"]

    else:

        source = (
            f"rtsp://{config['camera']['username']}:"
            f"{config['camera']['password']}@"
            f"{config['camera']['ip']}:"
            f"{config['camera']['port']}"
            f"{config['camera']['stream']}"
        )

    cap = cv2.VideoCapture(source)

    if not cap.isOpened():
        raise Exception("Unable to open camera/video.")

    return cap