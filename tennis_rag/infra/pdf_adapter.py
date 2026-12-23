import pdfplumber


class PdfPlumberReader:
    def extract_text(self, pdf_path: str) -> str:
        full_text = []
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text(layout=True)
                if text:
                    full_text.append(text)
        return "\n".join(full_text)
