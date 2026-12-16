ISOLATION_LEVELS = {
    "none": 0,
    "contact": 1,
    "droplet": 2,
    "airborne": 3
}


def check_gender_compatibility(bed, request):

    bed_gender_rule = bed.gender_rule.strip().lower()
    patient_gender = request.gender.strip().lower()

    if bed_gender_rule not in ("any", "male", "female"):
        return False

    if patient_gender not in ("male", "female"):
        return False

    if bed_gender_rule == "any":
        return True

    return bed_gender_rule == patient_gender


def check_isolation_compatibility(bed, request):

    bed_isolation = bed.isolation_type.strip().lower()
    required_isolation = request.needs_isolation.strip().lower()

    if bed_isolation not in ISOLATION_LEVELS:
        return False

    if required_isolation not in ISOLATION_LEVELS:
        return False

    return (
        ISOLATION_LEVELS[bed_isolation]
        >= ISOLATION_LEVELS[required_isolation]
    )


def check_ward_compatibility(bed, request):

    return (
        bed.ward.strip().lower()
        == request.requested_ward.strip().lower()
    )


def is_bed_compatible(bed, request):

    if bed.status.strip().lower() != "available":
        return False

    if not check_ward_compatibility(bed, request):
        return False

    if not check_gender_compatibility(bed, request):
        return False

    if not check_isolation_compatibility(bed, request):
        return False

    return True
