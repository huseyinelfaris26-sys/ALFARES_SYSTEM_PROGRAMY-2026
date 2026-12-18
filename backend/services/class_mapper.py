import json

with open(
    "models/classes_ar.json",
    "r",
    encoding="utf-8"
) as f:

    CLASSES = json.load(f)


def get_class_name(class_id):

    class_id = str(class_id)

    if class_id in CLASSES:

        return CLASSES[class_id]

    return {
        "english": "unknown",
        "arabic": "غير معروف"
    }
