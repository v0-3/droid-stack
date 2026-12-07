cat > totals.py <<'PY'
def total(text):
    result = 0
    for line in text.split("\n"):
        result += int(line or 1)
    return result
PY
