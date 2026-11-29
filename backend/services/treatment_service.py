import json

with open(
    "models/pest_treatments.json",
    "r",
    encoding="utf-8"
) as f:

    TREATMENTS = json.load(f)


def get_treatment(name):

    return TREATMENTS.get(
        name,
        {
            "arabic": name,
            "risk": "unknown",
            "treatment": [
                "راجع قاعدة بيانات EPPO"
            ]
        }
    )
