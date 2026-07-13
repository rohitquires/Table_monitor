from ultralytics import YOLO


def load_model(model_path):
    return YOLO(model_path)


def detect(model, frame, confidence, split_line):

    results = model(frame, conf=confidence, verbose=False)[0]

    output_frame = results.plot()

    # Region 1
    r1_person = False
    r1_bowl = False
    r1_table = False

    # Region 2
    r2_person = False
    r2_bowl = False
    r2_table = False

    for box in results.boxes:

        x1, y1, x2, y2 = box.xyxy[0]
        class_id = int(box.cls[0])

        center_x = int((x1 + x2) / 2)

        if center_x <= split_line:

            if class_id == 0:
                r1_bowl = True

            elif class_id == 1:
                r1_person = True

            elif class_id == 2:
                r1_table = True

        else:

            if class_id == 0:
                r2_bowl = True

            elif class_id == 1:
                r2_person = True

            elif class_id == 2:
                r2_table = True

    left_dirty = r1_bowl and r1_table and not r1_person
    right_dirty = r2_bowl and r2_table and not r2_person

    return output_frame, left_dirty, right_dirty