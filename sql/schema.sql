SELECT * FROM beds
WHERE bed_id = 'B101';

SELECT * FROM cleaning_tasks;

SELECT * FROM patients
WHERE patient_ref = 'patient101';

select * from beds;

SELECT * FROM cleaning_tasks
WHERE bed_id = 'B101';

SELECT * FROM cleaning_tasks
WHERE task_id = 1;

SELECT * FROM beds
WHERE bed_id = 'B101';

SELECT bed_id, ward, status, current_patient_ref
FROM beds
WHERE bed_id IN ('B101', 'B103');

SELECT * FROM cleaning_tasks
WHERE bed_id = 'B101';

DESCRIBE adt_events;

SELECT * FROM adt_events;

SELECT bed_id, status, current_patient_ref
FROM beds;

SELECT *
FROM adt_events
ORDER BY source_seq;

USE hospital_bed_management;

DESCRIBE bed_requests;



INSERT INTO patients (patient_ref, gender, created_at)
VALUES ('assignment_patient_001', 'male', NOW());

SELECT * FROM patients
WHERE patient_ref = 'assignment_patient_001';

SELECT * FROM beds
WHERE bed_id = 'B106';

SELECT * FROM bed_requests
WHERE request_id = 2;

SELECT * FROM beds
WHERE bed_id = 'B106';

SELECT * FROM bed_requests
WHERE request_id = 2;

SELECT * FROM beds
WHERE bed_id = 'B106';


SELECT * FROM bed_requests
WHERE request_id IN (3, 4);

SHOW TABLE STATUS
WHERE Name = 'beds';