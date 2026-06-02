import fitz  # pymupdf

def extract_text(file):
    file.seek(0)  # ✅ Reset stream to start before reading
    pdf = fitz.open(stream=file.read(), filetype="pdf")
    text = ""
    for page in pdf:
        text += page.get_text()
    return text