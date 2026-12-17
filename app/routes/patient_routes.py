from flask import Blueprint, request, jsonify
from app.services.patient_flow_service import PatientFlowService

patient_bp = Blueprint("patient", __name__)

@patient_bp.route("/patients/admit", methods=["POST"])
def admit_patient():

    data = request.get_json()

    if not data:
        return jsonify({
            "status": "error",
            "message": "JSON data is required"
        }), 400

    result, status_code = PatientFlowService.admit_patient(
        patient_ref=data.get("patient_ref"),
        gender=data.get("gender"),
        bed_id=data.get("bed_id")
    )

    return jsonify(result), status_code



@patient_bp.route("/patients/discharge", methods=["POST"])
def discharge_patient():

    data = request.get_json()

    if not data:
        return jsonify({
            "status": "error",
            "message": "JSON data is required"
        }), 400

    result, status_code = PatientFlowService.discharge_patient(
        patient_ref=data.get("patient_ref")
    )

    return jsonify(result), status_code



@patient_bp.route("/patients/transfer", methods=["POST"])
def transfer_patient():

    data = request.get_json()

    if not data:
        return jsonify({
            "status": "error",
            "message": "JSON data is required"
        }), 400

    result, status_code = PatientFlowService.transfer_patient(
        patient_ref=data.get("patient_ref"),
        destination_bed_id=data.get("destination_bed_id")
    )

    return jsonify(result), status_code
