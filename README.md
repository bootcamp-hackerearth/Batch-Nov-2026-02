
# HC-CP-02-PS : Bed Management & Capacity Planning


A Python command-line (CLI) application that helps a hospital manage its beds: which beds exist, which patients are in them, who is waiting for a bed, which beds are being cleaned, and how full each ward will be in the next 24 and 72 hours.


## Problem Statement
Bed status is tracked on whiteboards and in separate systems, so admissions, transfers and discharges are
delayed and emergency patients board for hours. Capacity forecasts are built manually and are often
inaccurate.
## Features

| ID | Feature | Description |
|---|---|---|
| F-01 | Bed Inventory | Manage and track bed details and availability. |
| F-02 | Admission, Discharge & Transfer Events | Handle patient admission, discharge, and transfer events. |
| F-03 | Bed State Transitions | Manage bed status changes through defined state transitions. |
| F-04 | Bed Requests | Create and manage bed requests with priority and eligibility rules. |
| F-05 | Assignment | Assign suitable available beds to patients based on defined constraints. |
| F-06 | Occupancy Forecast | Forecast future bed occupancy and capacity. |
| F-07 | Feed Health | Monitor ADT feed health, detect missing events, and track synchronization status. |

- **Bed Inventory:** Add, list, and filter beds by ward or status; update bed details and manage bed states.

- **Patient Flow:** Handle patient admission, discharge, and transfer; track bed status changes using `status_since`.

- **Event Processing Rules:**
  - Event identity is defined by `(source_system, source_seq)`.
  - Events are processed in sequence order for each source system; out-of-order events are held until missing events arrive.
  - Duplicate events are detected and rejected.
  - Invalid discharges are flagged as anomalies without changing the bed state.

- **Bed Requests and Assignment:** Manage prioritized waiting requests, validate isolation and gender compatibility, and maintain assignment history.

- **Cleaning Management:** Move discharged beds to `cleaning`, enforce a 60-minute cleaning deadline, and generate overdue alerts.

- **Occupancy Forecasting:** Monitor current ward occupancy and generate 24-hour and 72-hour occupancy forecasts using historical data.
## Modules

| S.No | Module | Description |
|---|---|---|
| 1 | Bed Inventory Management | Add beds, view all and available beds, filter by ward and status, update bed information, and manage bed states. |
| 2 | Patient Flow Management | Handle patient admission, discharge, and transfer; maintain ADT event history; detect duplicate and out-of-order events; and track patient movements. |
| 3 | Bed Request and Assignment | Create and manage bed requests, view waiting requests, calculate priorities, validate isolation and gender restrictions, assign beds, and maintain assignment history. |
| 4 | Cleaning and Forecast | Manage cleaning tasks, track 60-minute cleaning deadlines, generate overdue alerts, monitor ADT feed health and stale-data warnings, and forecast ward occupancy for 24 and 72 hours. |

**ADT** = Admission, Discharge, Transfer.
## Sprint 1 Learnings Implemented 

Topics Implemented :

- Object-Oriented Programming (OOP)
- Classes, objects, inheritance, and polymorphism
- Python dunder methods.
- Exception handling and custom exceptions
- File handling and JSON persistence
- Generators
- Pytest for testing.
## Project Structure
```text
.
├── main.py   
├── exceptions.py
├── models/              
│   ├── bed.py
│   ├── bed_request.py
│   ├── bed_assignment.py
│   ├── adt_event.py
│   └── cleaning_task.py
├── services/
│   ├── bed_service.py
│   ├── patient_flow.py
│   ├── request_service.py
│   ├── assignment_service.py
│   ├── compatibility.py
│   ├── priority.py
│   ├── priority_queue.py
│   ├── cleaning_service.py
│   ├── ward_occupancy.py
│   ├── forecast_service.py
│   └── adt_feed_monitor.py
├── tests/                         
│   ├── test_acceptance_requests.py
│   ├── test_bed_inventory.py
│   ├── test_cleaning_and_occupancy.py
│   └── test_patientflow.py
├── storage/
│   └── json_storage.py
└── data/
    ├── beds.json
    ├── patient_flow.json
    ├── bed_requests.json
    ├── bed_assignments.json
    └── historical_data.json
```                       
## Setup

### Requirements
- Python 
- Git 

### Clone the Repository

```bash
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-02.git
cd Batch-Nov-2026-02
```

### Create and Activate Virtual Environment

```bash
python -m venv venv
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install pytest pytest-cov 
```
## Test Scenarios

| ID | Test Scenario | Description |
|---|---|---|
| T-01 | Occupied Bed Never Offered | Verify that occupied beds are excluded from available bed assignments. |
| T-02 | Isolation Filter | Verify that patients are assigned only to beds matching their isolation requirements. |
| T-03 | Out-of-Order Events | Verify that ADT events are held until missing events arrive and processed in sequence. |
| T-04 | Duplicate Event | Verify that duplicate ADT events are detected and ignored. |
| T-05 | Cleaning Alert | Verify that overdue cleaning tasks trigger alerts after the 60-minute deadline. |
| T-06 | Stale Feed | Verify that stale ADT feeds are detected and new assignments are restricted. |
| T-07 | Priority Order | Verify that bed requests are sorted according to their priority scores. |
| T-08 | Forecast Accuracy | Two months of synthetic historical data | Verify that error_last_week_mae is lower than the naive forecasting baseline. |

### Key Bed Inventory Test Cases

|S.No | Test Case | Description |
|---|---|---|
| 1 | Add Bed | Verify that new beds are successfully added to the inventory. |
| 2 | Duplicate Bed Prevention | Ensure duplicate bed IDs are not added. |
| 3 | Filter Beds by Ward | Verify that beds can be filtered based on ward. |
| 4 | Bed State Transition | Verify valid bed status updates and reject invalid transitions. |
| 5 | Occupied Bed Validation | Ensure a patient reference is required before marking a bed as occupied. |
| 6 | Invalid Bed Status | Ensure unsupported bed statuses are rejected. |
| 7 | JSON Persistence | Verify that bed details are correctly saved and loaded from JSON storage. |


## How to Run

Run the application from the project root directory:

```bash
python main.py
```

The program displays a CLI menu. Select a number to perform an action, such as adding a bed, admitting a patient, creating a bed request, or viewing ward occupancy.

All application data is stored as JSON files in the `data/` directory.

## How to Run the Tests

Run all test cases with detailed output:

```bash
python -m pytest -v
```

Pytest automatically discovers and executes all test files in the `tests/` directory.

## Future Work (Stage 2)

- Develop a REST API using Flask
- Replace JSON file storage with an SQL database using SQLAlchemy ORM.
