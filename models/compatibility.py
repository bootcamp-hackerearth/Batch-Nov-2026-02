

def check_gender_compatibility(bed,request):

    bed_gender_rule=bed["gender_rule"]
    patient_gender=request["gender"]

    if bed_gender_rule=="any":
        return True

    if patient_gender==bed_gender_rule:
        return True

    return False

def check_isolation_compatibility(bed,request):


    bed_isolation=bed["isolation_type"]
    required_isolation=request["isolation_requirement"]

    return bed_isolation==required_isolation


def is_bed_compatible(bed,request):
    if bed["status"]!="available":
        return False

    if bed["ward"]!=request["ward"]:
        return False

    if not check_gender_compatibility(bed,request):
        return False
    if not check_isolation_compatibility(bed,request):
        return False

    return True

