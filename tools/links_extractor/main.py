import fitz  # PyMuPDF

doc = fitz.open("/home/sarath-s/Downloads/Sarath S - ATS Resume-1.pdf")

def get_links(doc):
    extracted_links = {}  # 1. Create a dictionary to hold all links
    for page in doc:
        links = page.get_links()  # 2. Remove 'doc' from get_links()
        for link in links:
            if 'uri' in link:
                text = page.get_textbox(link["from"]).strip()
                url = link['uri']
                extracted_links[text] = url  # 3. Store each link in the dictionary
    return extracted_links  # 4. Return after all pages are checked

# 5. Pass 'doc' into the function and print the result
print(get_links(doc))
