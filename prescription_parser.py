import re


# ============================================================
# COMMON MEDICINE NAME PATTERNS
# ============================================================

MEDICINE_SUFFIXES = (
    "mab",
    "nib",
    "vir",
    "azole",
    "olol",
    "pril",
    "sartan",
    "statin",
    "cillin",
    "cycline",
    "mycin",
    "floxacin",
    "oxacin",
    "prazole",
    "setron",
    "formin",
    "gliptin",
    "gliflozin",
    "tidine",
    "terol",
    "lukast",
    "dipine",
    "semide",
    "sone",
    "solone",
    "fenac",
    "profen",
)


# ============================================================
# REGEX PATTERNS
# ============================================================

STRENGTH_PATTERN = re.compile(
    r"\b\d+(?:\.\d+)?\s*"
    r"(?:mg|mcg|g|kg|ml|mL|iu|IU|%|mg/ml|mg/mL)\b",
    re.IGNORECASE
)


DOSAGE_PATTERN = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:tablet|tablets|tab|tabs|"
    r"capsule|capsules|cap|caps|drop|drops|"
    r"ml|mL|puff|puffs|spoon|teaspoon)\b",
    re.IGNORECASE
)


FREQUENCY_PATTERN = re.compile(
    r"\b("
    r"once|twice|thrice|"
    r"daily|"
    r"morning|afternoon|evening|night|"
    r"od|bd|tds|tid|qid|"
    r"q\d+h|"
    r"\d+\s*(?:times|x)\s*(?:a|per)?\s*day"
    r")\b",
    re.IGNORECASE
)


INSTRUCTION_PATTERN = re.compile(
    r"\b("
    r"before food|after food|with food|"
    r"empty stomach|"
    r"before meal|after meal|"
    r"at bedtime|"
    r"with water|"
    r"as directed"
    r")\b",
    re.IGNORECASE
)


# ============================================================
# CLEAN OCR LINE
# ============================================================

def clean_line(line: str):

    line = line.strip()

    # Remove excessive spaces
    line = re.sub(r"\s+", " ", line)

    return line


# ============================================================
# MEDICINE NAME HEURISTIC
# ============================================================

def looks_like_medicine(text: str):

    text_lower = text.lower()

    # Ignore obvious prescription metadata
    ignored_words = [
        "prescription",
        "patient",
        "name",
        "age",
        "gender",
        "diagnosis",
        "doctor",
        "date",
        "address",
        "phone",
        "mobile",
        "hospital",
        "clinic",
        "rx",
        "follow up",
        "ayushman",
        "card",
    ]

    for word in ignored_words:

        if word in text_lower:
            return False


    # A line containing only numbers is NOT a medicine
    if re.fullmatch(
        r"[\d\s./:-]+",
        text
    ):
        return False


    # Very short OCR fragments are usually noise
    if len(text) < 3:
        return False


    # If strength exists, this is a strong candidate
    if STRENGTH_PATTERN.search(text):

        return True


    # Medicine-like suffix
    words = re.findall(
        r"[A-Za-z]+",
        text
    )

    for word in words:

        word_lower = word.lower()

        for suffix in MEDICINE_SUFFIXES:

            if (
                len(word_lower) > len(suffix) + 2
                and word_lower.endswith(suffix)
            ):
                return True


    return False


# ============================================================
# EXTRACT MEDICINE NAME
# ============================================================

def extract_medicine_name(text: str):

    original = text.strip()

    # Remove strength
    name = STRENGTH_PATTERN.sub(
        "",
        original
    )

    # Remove dosage
    name = DOSAGE_PATTERN.sub(
        "",
        name
    )

    # Remove frequency
    name = FREQUENCY_PATTERN.sub(
        "",
        name
    )

    # Remove instructions
    name = INSTRUCTION_PATTERN.sub(
        "",
        name
    )

    # Remove common separators
    name = re.sub(
        r"[\(\)\[\],;:/]+",
        " ",
        name
    )

    name = re.sub(
        r"\s+",
        " ",
        name
    ).strip()


    return name


# ============================================================
# PARSE ONE LINE
# ============================================================

def parse_medicine_line(line: str):

    strength_match = STRENGTH_PATTERN.search(line)

    dosage_match = DOSAGE_PATTERN.search(line)

    frequency_match = FREQUENCY_PATTERN.search(line)

    instruction_match = INSTRUCTION_PATTERN.search(line)


    strength = (
        strength_match.group(0)
        if strength_match
        else None
    )

    dosage = (
        dosage_match.group(0)
        if dosage_match
        else None
    )

    frequency = (
        frequency_match.group(0)
        if frequency_match
        else None
    )

    instructions = (
        instruction_match.group(0)
        if instruction_match
        else None
    )


    medicine_name = extract_medicine_name(
        line
    )


    if not medicine_name:
        return None


    # Confidence is intentionally conservative.
    confidence = 0.50


    if strength:
        confidence += 0.15

    if dosage:
        confidence += 0.10

    if frequency:
        confidence += 0.10

    if instructions:
        confidence += 0.05


    confidence = min(
        confidence,
        0.95
    )


    return {
        "medicine_name": medicine_name,
        "strength": strength,
        "dosage": dosage,
        "frequency": frequency,
        "instructions": instructions,
        "confidence": round(
            confidence,
            2
        ),
        "needs_review": confidence < 0.80
    }


# ============================================================
# MAIN PRESCRIPTION PARSER
# ============================================================

def parse_prescription_text(
    full_text: str
):

    if not full_text:
        return {
            "medicines": []
        }


    raw_lines = full_text.splitlines()


    lines = [
        clean_line(line)
        for line in raw_lines
        if clean_line(line)
    ]


    # --------------------------------------------------------
    # Find Rx section
    # --------------------------------------------------------

    rx_index = None

    for index, line in enumerate(lines):

        if re.search(
            r"^\s*(Rx|R/x|Prescription)\s*:?\s*$",
            line,
            re.IGNORECASE
        ):

            rx_index = index
            break


    # If Rx exists, prioritize text after Rx
    if rx_index is not None:

        candidate_lines = lines[
            rx_index + 1:
        ]

    else:

        candidate_lines = lines


    medicines = []


    # --------------------------------------------------------
    # Parse candidate lines
    # --------------------------------------------------------

    for line in candidate_lines:

        if not looks_like_medicine(line):
            continue


        medicine = parse_medicine_line(
            line
        )


        if medicine:

            medicines.append(
                medicine
            )


    # --------------------------------------------------------
    # Remove duplicates
    # --------------------------------------------------------

    unique = {}

    for medicine in medicines:

        key = (
            medicine["medicine_name"]
            .lower()
            .strip()
        )

        if key not in unique:

            unique[key] = medicine


    medicines = list(
        unique.values()
    )


    return {
        "medicines": medicines
    }