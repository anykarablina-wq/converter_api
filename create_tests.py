from docx import Document
from PIL import Image

# Создаём тестовый DOCX
doc = Document()
doc.add_heading("Test Document", 0)
doc.add_paragraph("This is a test document for conversion API.")
doc.add_paragraph("Second paragraph with some text.")
doc.save("test_doc.docx")
print("Created test_doc.docx")

# Создаём тестовое PNG (синий квадрат 100x100)
img = Image.new("RGB", (100, 100), color=(0, 100, 200))
img.save("test_image.png")
print("Created test_image.png")
