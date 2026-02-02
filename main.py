import os
import json
import re

# =========================================================
# FOLDERS
# =========================================================
input_folder = "sample_reports"
output_folder = "outputs"
summary_folder = os.path.join(output_folder, "summaries")
abnormal_folder = os.path.join(output_folder, "abnormalities")

for folder in [output_folder, summary_folder, abnormal_folder]:
    os.makedirs(folder, exist_ok=True)


# =========================================================
# CLEAN TEXT  (FIX: keep newlines to avoid repetition)
# =========================================================
def clean_text(text):
    lines = []
    for line in text.splitlines():
        line = line.replace("\t", " ")
        line = re.sub(r"\s+", " ", line).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


# =========================================================
# EXTRACT PATIENT INFO
# =========================================================
def extract_patient_info(text):

    def extract_field(field):
        pattern = rf"{field}\s*[:\-]\s*(.*?)(?=\s+[A-Z][a-zA-Z ]+\s*:|$)"
        match = re.search(pattern, text)
        return match.group(1).strip() if match else "Unknown"

    return {
        "name": extract_field("Name|Patient Name"),
        "age": extract_field("Age"),
        "gender": extract_field("Gender"),
        "report_type": extract_field("Report Type"),
        "lab_name": extract_field("Lab Name"),
        "date": extract_field("Date")
    }


# =========================================================
# EXTRACT TEST TABLE
# =========================================================
def extract_tests_from_table(text):
    tests = []
    table_started = False

    for line in text.splitlines():

        if "Test Name" in line and "Value" in line:
            table_started = True
            continue

        if not table_started:
            continue

        if line.strip() == "":
            break

        parts = re.split(r'\s{2,}', line.strip())

        if len(parts) < 4:
            continue

        test_name, value, unit, range_str = parts[:4]

        try:
            value = float(value)

            if "-" in range_str:
                low, high = map(float, range_str.split("-"))
            else:
                low = high = value

            tests.append({
                "test_name": test_name,
                "value": value,
                "unit": unit,
                "low": low,
                "high": high
            })

        except:
            continue

    return tests


# =========================================================
# ANALYZE TESTS
# =========================================================
def analyze_tests(tests):
    for t in tests:
        if t["value"] < t["low"]:
            t["status"] = "LOW"
        elif t["value"] > t["high"]:
            t["status"] = "HIGH"
        else:
            t["status"] = "NORMAL"
    return tests


# =========================================================
# HEALTH SCORE
# =========================================================
def health_score(tests):
    abnormal_count = sum(1 for t in tests if t["status"] != "NORMAL")

    if abnormal_count == 0:
        return "Excellent"
    elif abnormal_count <= 2:
        return "Moderate"
    else:
        return "Needs Attention"


# =========================================================
# HUMAN READABLE SUMMARY (NEW)
# =========================================================
def generate_human_summary(name, tests, grade):

    abnormal = [t for t in tests if t["status"] != "NORMAL"]

    if not abnormal:
        return (
            f"{name}'s blood report looks healthy. "
            f"All parameters are within the normal range. "
            f"Overall condition is excellent."
        )

    elif len(abnormal) <= 2:
        issues = ", ".join(t["test_name"] for t in abnormal)
        return (
            f"Minor deviations observed in {issues}. "
            f"Most results are normal but monitoring is advised. "
            f"Overall health grade is {grade}."
        )

    else:
        issues = ", ".join(t["test_name"] for t in abnormal)
        return (
            f"Multiple abnormal values detected including {issues}. "
            f"Medical consultation is recommended. "
            f"Overall health grade is {grade}."
        )


# =========================================================
# HELPER TEXT FUNCTIONS
# =========================================================
def generate_test_info(tests):
    return "\n".join(
        f"{t['test_name']}: {t['value']} {t['unit']} (Normal: {t['low']}-{t['high']}) Status: {t['status']}"
        for t in tests
    )


def generate_abnormalities(tests):
    abnormal = [
        f"{t['test_name']}: {t['value']} {t['unit']} (Normal: {t['low']}-{t['high']}) - {t['status']}"
        for t in tests if t["status"] != "NORMAL"
    ]
    return "\n".join(abnormal) if abnormal else "All test values are normal."


# =========================================================
# MAIN PROCESSING LOOP
# =========================================================
for filename in os.listdir(input_folder):

    if not filename.endswith(".txt"):
        continue

    with open(os.path.join(input_folder, filename), "r", encoding="utf-8") as f:
        raw_text = f.read()

    cleaned_text = clean_text(raw_text)

    patient_info = extract_patient_info(cleaned_text)
    tests = analyze_tests(extract_tests_from_table(cleaned_text))
    grade = health_score(tests)

    # ---------------- JSON ----------------
    with open(os.path.join(output_folder, filename.replace(".txt", ".json")), "w") as jf:
        json.dump({"patient_info": patient_info, "tests": tests}, jf, indent=4)

    # ---------------- SUMMARY ----------------
    human_summary = generate_human_summary(patient_info["name"], tests, grade)

    with open(os.path.join(summary_folder, "summary_" + filename), "w") as sf:
        sf.write(
            f"Patient Summary\n"
            f"----------------------\n"
            f"Name        : {patient_info['name']}\n"
            f"Age         : {patient_info['age']}\n"
            f"Gender      : {patient_info['gender']}\n"
            f"Report Type : {patient_info['report_type']}\n"
            f"Lab Name    : {patient_info['lab_name']}\n"
            f"Report Date : {patient_info['date']}\n"
            f"Health Grade: {grade}\n\n"
            f"Test Results\n"
            f"----------------------\n"
            f"{generate_test_info(tests)}\n\n"
            f"Report Summary\n"
            f"----------------------\n"
            f"{human_summary}\n"
        )

    # ---------------- ABNORMALITIES ----------------
    with open(os.path.join(abnormal_folder, "abnormal_" + filename), "w") as af:
        af.write(generate_abnormalities(tests))

    print(f"✅ Processed: {filename}")

print("🎉 All reports processed successfully!")
