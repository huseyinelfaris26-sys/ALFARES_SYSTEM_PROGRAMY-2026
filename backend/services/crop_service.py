def recommend_crop(
    nitrogen,
    phosphorus,
    potassium,
    temperature,
    humidity,
    ph,
    rainfall
):

    if rainfall > 180:
        return "Rice"

    if temperature > 25:
        return "Corn"

    if ph >= 6 and ph <= 7.5:
        return "Wheat"

    return "Barley"
