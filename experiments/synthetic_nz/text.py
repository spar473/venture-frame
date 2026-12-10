# Synthetic NZ venture panel: invented ventures, founders and investors with planted rules.
# This checks methods and pipelines. It says nothing about any real company, investor or fund.
"""Read only the explicitly stated template assertion; boilerplate stays unratable."""


def rating_from_text(text, criterion):
    name = criterion["name"]
    prefixes = (
        f"The invented update records {name}: ",
        f"An invented summary describes {name} as ",
        f"The synthetic note states {name}: ",
    )
    for prefix in prefixes:
        if text.startswith(prefix) and text.endswith("."):
            value = text[len(prefix) : -1]
            if criterion["numeric"]:
                try:
                    return f"{float(value):.4f}"
                except ValueError:
                    return "missing"
            if value in criterion["labels"]:
                return str(criterion["labels"].index(value) + 1)
    return "missing"
